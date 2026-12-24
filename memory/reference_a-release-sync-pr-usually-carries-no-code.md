---
name: a-release-sync-pr-usually-carries-no-code
description: The fleet's "sync main/beta back into development" PRs almost always carry zero content; measure compare/development...main ahead_by before treating one as drift, and never squash one
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

2026-09-09 the fleet had **129 open PRs**, and **65 of them were release
automation**: 44 `chore(release): sync main|beta back into development` and 21
`chore(release): <version>-unstable.<stamp>`. They looked like a backlog of
un-backported hotfixes. Three of them even showed real diffs in the GitHub UI
(openregister #3292 showed 4 files, opencatalogi #1356 showed 16).

The PR's own `changed_files` is the trap: it is measured from a **stale merge
base**, so a branch cut weeks ago shows content that `development` has long
since acquired by another route. The number that answers the question is the
branch comparison:

```bash
gh api "repos/ConductionNL/$r/compare/development...main" --jq '[.ahead_by, ([.files[]?]|length)]'
```

Measured across all 21 repos: **`main` ahead by 0 commits and 0 files in 20 of
them.** The one exception, zaakafhandelapp, was ahead by 2 commits with **0
changed files**: pure merge commits. So no code was missing from `development`
anywhere, and all 44 syncs were closable noise.

🔑 **`ahead_by` and the file count together.** `ahead_by > 0` with zero files is
ancestry only. Ruben's call was to close all 65 with the measurement recorded on
each.

⚠️ **If you do merge one, use `--merge`, never `--squash`** →
[[squashing-a-promotion-pr-reverts-the-targets-commits]]. A squash copies the
files and discards the relationship, so the merge base never moves and the next
promotion stays just as blocked.

⚠️ **The version-bump half is a treadmill** →
[[merging-a-release-bump-pr-opens-another-one]]. Closing 21 of them at 08:00 had
10 back by 09:30. Neither merging nor closing empties that list, so do not count
them as debt.
