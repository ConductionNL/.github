---
name: merging-a-release-bump-pr-opens-another-one
description: The release workflow opens a version-bump PR on every push to development, so merging one is itself a push and opens the next; "zero open PRs" is not a reachable state.
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
---
⛔ **SUPERSEDED 2026-09-10 AND WRONG. DO NOT ACT ON THIS FILE.**
Merging a bump PR does NOT open another: a guard added 2026-08-21 skips the
release job for a `chore(release)` commit. Proven by experiment on openregister
#3572. Acting on the advice below left 20 of 21 repos behind their own published
tags. → [[merging-a-release-bump-pr-terminates]]
---

dossiq #1642 (`chore(release): 0.3.11-unstable.20260901211251`, one line in
`appinfo/info.xml`) merged at 21:28:41Z. dossiq #1643
(`chore(release): 0.3.11-unstable.20260901212830`, the same one line) was opened
at **21:30:50Z** — two minutes later, by the release workflow, because merging
the first one was itself a push to `development`.

🔑 **So a goal phrased as "merge everything / no open PRs" is unreachable by
construction.** Merge a bump when you actually want that version on
`development`; do not merge them to empty the list. The workflow supersedes its
own previous bump branch, so leaving them open costs nothing.

⚠️ **Two other things live in that same open-PR list and are NOT yours to
merge:**

- **another session's in-flight work.** It appears under `--author @me` because
  the whole fleet runs on one account. openregister #3303 (11 files) and #3315
  (97 files) were both opened by a parallel session while I worked. Judge by the
  branch name and the diff, never by the author.
- **`beta -> main` release promotions**, which are a different train from
  "merged to development" entirely.

⚠️ **And the sweep itself is easy to get wrong.** This returned EMPTY the first
time:

```bash
gh pr list --repo "ConductionNL/$r" --author "@me" --state open \
  -q '.[]|"  \($r) #\(.number)"'      # $r is a SHELL var; jq has no $r -> error -> no output
```

An empty result from a broken query reads exactly like "nothing open". The
corrected query found five PRs. Same family as
[[the-query-decided-the-answer]] and
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
