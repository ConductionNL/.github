---
name: jq-null-is-truthy-in-shell
description: "gh api ... --jq on a 404 or empty array prints the literal string \"null\", which shell -n treats as present — reporting success over every failure"
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-24T21:33:10.996Z
  hub: hub_ci-probe-design
  visibility: public
---

`gh api ... --jq <expr>` on a **404 response** or an **empty array** does not print
nothing. It prints the literal four characters `null`. Shell `[ -n "$x" ]` treats that
as a non-empty value, so a presence check reports **success on every failure**.

Hit twice in one session (2026-08-24), both times producing a confidently wrong report:

1. `gh api repos/O/R/branches/<branch> --jq .name` — the 404 body has no `.name`, so jq
   emitted `null`. My `[ -n "$b" ]` guard printed "**templates branch EXISTS**" for
   **15 repos where no such branch existed**. I acted on it before `git ls-remote`
   contradicted it.
2. `gh pr list ... --jq '.[0]|"\(.number) \(.state)"'` — on an empty array `.[0]` is
   null, and the interpolation produced `"null null"`. Reported a PR in **22 repos that
   had none**.

**The fix — compare a value, never test emptiness:**

    n=$(gh api "repos/O/R/contents/DIR?ref=B" --jq 'if type=="array" then length else 0 end')
    case "$n" in ''|*[!0-9]*) n=0;; esac
    [ "$n" -ge 4 ] && echo present

Or make the shape impossible to fake: `git ls-remote --heads <url> | grep -c <branch>`
answers with a **count**, and a count cannot be "null".

🔑 **The tell is uniformity.** Fifteen repos answering identically, or every row in a
sweep looking the same, is the signature of a probe that cannot fail — not of a fleet in
perfect agreement. When a check reports 100% success across things you know differ,
distrust the check before believing the result.

Same family as [[the-instrument-reported-success-four-times]] and the wrapper that
printed `ok` 46× over 404s (`'?' == '?'`) — an ambiguous state with a default that reads
as the innocent branch.
