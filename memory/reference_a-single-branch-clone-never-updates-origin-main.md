---
name: a-single-branch-clone-never-updates-origin-main
description: "`git clone -b X --depth N` implies --single-branch: `git fetch origin main` then only writes FETCH_HEAD and `origin/main` stays frozen, so a merge/restore 'from origin/main' uses a stale main (thematiq, 12 Dec 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-12T14:32:46.773Z
  visibility: public
---

12 Dec 2026, thematiq VNG PR #3287: the lane clone was made with `git clone --depth 50 -b development`. That implies `--single-branch`, so the remote refspec only covers `development`. `git fetch -q origin main` exited 0 but only wrote FETCH_HEAD; `refs/remotes/origin/main` stayed at an old commit (7ffa957a while the real main was fa921685). I restored 54 files "from origin/main" and merged against it, then the PR read CONFLICTING and a test file main had just added was deleted.

Also seen the same day: a lane's merge of main into its branch kept "ours" for 54 files it never changed (46 openspec specs lost main's `@e2e` exclusion updates, package-lock reverted). GitHub called the PR MERGEABLE: a bad resolution is invisible to mergeability.

**How to apply:**
- Fetch with an explicit refspec: `git fetch origin +refs/heads/main:refs/remotes/origin/main`, and confirm with `git ls-remote origin refs/heads/main` (the authority) before merging or restoring from it.
- Prefer full clones for lane work (design-system depth 50 also fails to check out).
- After merging main into a branch: `git diff --name-only origin/main` must list only the branch's own files (`git diff --name-only <base> <pre-merge-head>`); restore every other file from origin/main, three-way-merge the overlap (`git merge-file`), regenerate generated files with the repo's own commands.

Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]], [[the-instrument-answers-about-something-adjacent]].
