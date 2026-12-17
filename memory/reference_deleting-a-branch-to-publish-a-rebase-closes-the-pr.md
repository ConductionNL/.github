---
name: deleting-a-branch-to-publish-a-rebase-closes-the-pr
description: The fleet-force-push guard blocks force-push, so delete-and-repush looks like the only way to publish a rebase; it CLOSES the open PR, and GitHub refuses to reopen it once the old head commit is gone
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

Rebasing a PR branch rewrites its history, so the push is non-fast-forward. `~/.claude/hooks/block-fleet-force-push.sh` blocks `--force` AND `--force-with-lease`, on every branch, including a feature branch nobody else touches. The obvious way out is `git push origin --delete <branch>` then push again.

**That closes the pull request.** GitHub closes a PR when its head branch is deleted. Re-pushing the same branch name does not reopen it, and `gh pr reopen` fails with `GraphQL: Could not open the pull request (reopenPullRequest)` because the PR still points at the pre-rebase head commit, which the rebase orphaned. The only recovery is a NEW PR, losing the number, the review history and any comments.

Cost on 2026-09-09: dossiq #2013 was closed this way mid-task and had to be reopened as #2031, with the body recovered via `gh pr view 2013 --json body -q .body`.

**How to apply.** The guard's own message names the fix: *"Fetch + merge, then push fast-forward."* On a PR branch that already exists remotely, `git merge origin/development` instead of `git rebase origin/development`. The merge commit is ugly and the squash-merge discards it anyway. Rebase only BEFORE the first push.

If a rebase already happened locally and the PR exists, you have two bad options and the merge is the cheaper one: `git reset --hard <last pushed sha>` then merge, rather than delete-and-repush.

Related: [[gh-pr-merge-delete-branch-closes-on-rejection]] (the same deletion hazard via `gh pr merge --delete-branch`), and hub_git-safety.md's note that the guard also blocks `commit --amend` plus force-push to strip a trailer.
