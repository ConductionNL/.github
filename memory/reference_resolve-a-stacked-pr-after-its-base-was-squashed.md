---
name: resolve-a-stacked-pr-after-its-base-was-squashed
description: after the PR below is squash-merged, merge development into the stacked branch, take development's side, then re-apply only the branch's own diff with git apply --3way
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

2026-10-04, keepiq clients-extension-gaps: nine PRs stacked, landed one by one with squash merges. Each later branch, merged with development, conflicted on files the PR below had changed after the stack was cut (lint fixes, a dev merge).

What worked every time, with no hand-merging:

1. `git merge origin/development`, then `git checkout --theirs <conflicted files>` and `git add` them (development holds the final version of the PR below).
2. For each conflicted file the branch itself changed: `git diff <branch base> <branch head> -- <file> > p.patch && git apply --3way p.patch` (the base is the commit of the PR below that the branch was cut from).
3. Check `git diff --name-only origin/development` is exactly the branch's own files, then format, lint and tests.

**Why:** `--theirs` alone loses the branch's own edits in shared files; `--ours` resurrects the old version of the PR below. Re-applying only the own diff keeps both. See [[hub_git-safety]], [[landing-squash-prs-in-series-needs-the-test-suite-between-merges]].

**Prevention (21 Oct 2026):** merge a STACK with `--merge` (merge commits), not `--squash`. Squashing the bottom PR made every PR above it CONFLICTING (OR #4745-4749, planninq #930/#933, filinq #1434/#1436/#1437, dossiq b28), and each one needed a lane round to merge development back in. With merge commits, filinq #1434→#1436→#1437 landed back to back with no conflicts.
