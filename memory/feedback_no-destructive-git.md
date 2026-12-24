---
name: no-destructive-git
description: Never use git reset, rebase, clean, checkout ., or any bulk file operation on repos shared by multiple agents
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

NEVER use these commands in submodule repos (openregister, opencatalogi, etc.):
- `git reset --hard` — destroys uncommitted work from other agents
- `git rebase` — rewrites history, causes push conflicts for other agents
- `git clean -f` / `git clean -fd` — deletes untracked files other agents created
- `git checkout .` / `git restore .` — reverts all working tree changes
- `git stash` (without asking) — hides other agents' in-progress work

**Why:** Multiple Claude agents run concurrently on the same filesystem. Any operation that targets ALL files (rather than specific files) will destroy other agents' uncommitted work. This has happened multiple times — a git clean destroyed 28 specs, a git reset wiped circular DI fixes, a branch switch lost recovery work.

**How to apply:**
- Only `git add` specific files by name, never `git add -A` or `git add .`
- Only `git checkout` specific files, never `git checkout .`
- Never rebase — use `git merge` or `git cherry-pick` instead
- If you need to undo changes, revert specific files only
- If a push is rejected (non-fast-forward), use `git pull --no-rebase` to merge, or cherry-pick your commit onto the updated branch
- Always ask the user before any operation that affects the entire working tree
- Use `git worktree` or Agent with `isolation: "worktree"` for branch-specific work
