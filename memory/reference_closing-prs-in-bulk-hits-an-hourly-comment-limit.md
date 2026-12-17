---
name: closing-prs-in-bulk-hits-an-hourly-comment-limit
description: "Bulk-closing PRs with `gh pr close --comment` dies on an HOURLY secondary limit that reports success; and `gh pr list --author` returns EMPTY for seconds after un-archiving a repo, so the close loop silently iterates nothing."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-31T08:40:00.000Z
  hub: dev-environment
  visibility: public
---

Draining 680 Dependabot PRs across 130 archived repos took **six passes**, because
two different mechanisms each produced *a tidy total and no error*.

## 1. `gh pr list --author` returns EMPTY right after un-archiving

Archiving makes a repo read-only, so the drain must un-archive → close → re-archive.
The loop listed the PRs **after** the un-archive PATCH. For seconds afterwards that
list comes back **empty** — the `--author` filter goes through the search index, and
un-archiving invalidates it. So the `while read` body never ran: no close attempted,
no failure printed, `TOTALS: prs=680 failed=0`, and every PR still open.

🔑 **Collect the numbers BEFORE un-archiving**, while the listing demonstrably works,
then close by number. Listing works fine *while archived*.

⚠️ The re-read straight after closing is also stale, so the script's own
`closed; N still open` line accuses itself falsely. Judge by a separate verification
pass, never by the loop's own tally → [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## 2. `--comment` is rate-limited HOURLY; the bare close is not

With the listing fixed, 71 closes failed on:

```
GraphQL: was submitted too quickly (addComment)
```

It is the **comment**, not the close. Comment creation sits under GitHub's secondary
*content-creation* limit, and that limit is **hourly, not per-burst**: after ~440
comments, pacing at 5s per close did not clear it and 35 still failed. Dropping
`--comment` made every remaining close succeed instantly.

🔑 For bulk closes, do not attach a comment. The closed state is the message. If an
explanation is genuinely needed, post ONE issue and reference it, or accept that the
run will take hours.

## What the errors looked like, and why they hid

- `gh pr close "" ...` (empty number) answers *"could not determine current branch:
  not a git repository"*, because with no argument it falls back to the current
  branch. That is the tell for cause 1, and it is easy to misread as a git problem.
- Piping the command into `tail` returns **tail's** exit status, so `$?` reads 0 and
  the failure vanishes. Capture with `err="$(... 2>&1 >/dev/null)"` instead.
- On snap `gh`, stderr always carries `cmd_run.go ... cannot start document portal`,
  so a captured error is never empty and *"failure text present"* proves nothing.
  Filter that line before reading → [[snap-gh-cannot-see-tmp-at-all]].

## The safe shape

A repo left un-archived is worse than one left with open PRs: Dependabot starts
opening new ones. Re-archive from a `trap ... EXIT INT TERM`, so an interrupted run
cannot strand one. Verified working when the run was killed mid-repo.

Final state 2026-08-31: 680 closed, 130 repos all `archived=true`, **150
human-authored PRs deliberately left open** — closing a person's PR is not the same
act as closing a bot's.
