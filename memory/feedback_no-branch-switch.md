---
name: no-branch-switch
description: Never switch git branches in submodules. Always use `git worktree add` for branch-specific work. This rule has been violated in practice; enforce strictly.
originSessionId: b04dd34a-ad2b-4572-b730-0bcebe35a7b5
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
Do NOT switch branches in submodule repos (openregister, opencatalogi, concurrentie-analyse, etc.) without explicit user approval. Default to `git worktree add` for any branch-specific work.

**Why:** Multiple Claude agents run in parallel across different conversations. Switching a submodule branch will torpedo another agent's work — they may have uncommitted changes, be mid-edit, or rely on the current branch state. The user has flagged this after real incidents. On 2026-04-18 I violated this rule in `concurrentie-analyse` (main → feature → main to create PR #5), which required a stash → pop recovery path and risked losing 11k diff lines of uncommitted work (Django UI + scripts + docs). The stash-apply in a new worktree approach (used to create PR #6) is the right pattern.

**How to apply:**
- Before any `git checkout`, `git switch`, `git stash`, or `git reset` in a submodule: **stop and use a worktree instead**. `git worktree add /tmp/worktrees/{repo}-{purpose} -b {branch} {base}` creates an isolated checkout that does not touch the main working tree.
- If you need a different branch's code, read it with `git show branch:path/to/file` instead of switching.
- Commit/push from the worktree; merge via PR.
- When done: `git worktree remove /tmp/worktrees/{name}` to clean up.
- If the submodule is already on the wrong branch, inform the user and let them decide.
- `git stash -u` is acceptable ONLY when you have no other option and the user has approved; otherwise, push uncommitted work to a WIP branch via a worktree before doing anything else.

## 2026-09-03: the same trap OUTSIDE a submodule, in my own clone

The rule above is about not disturbing other agents. There is a second cost that
bites even in a private clone nobody else touches: **the branch you are on is
state that survives across unrelated steps.**

I created `feat/attachments-are-files-on-the-publication`, then — an hour of work
later, for an unrelated purpose (copying current code into a fresh test instance)
— ran `git checkout development && git pull`. Every file edit afterwards, and
then `git commit`, landed on **local `development`**. `gh pr create` caught it
only at the end, with "No commits between development and feat/…", which reads
like the orphaned-commit failure and is not.

🔑 **Print `git branch --show-current` in the same command as the commit.** A
commit is the wrong place to discover which branch you are on.

Recovery, when nothing has been pushed: `git branch -f <feature> <sha>`,
`git checkout <feature>`, `git branch -f development origin/development`. Check
`git rev-parse origin/development` FIRST — if the bad commit was pushed to
development this becomes a different and much worse problem.

⚠️ It also hid a second defect: `git add` had been given an explicit file list,
so `appinfo/info.xml` — the entry that actually registers the new command — was
never staged and the commit looked complete. Read `git status --porcelain` after
committing, not just the commit output.
