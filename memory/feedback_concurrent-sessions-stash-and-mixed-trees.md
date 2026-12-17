---
name: concurrent-sessions-stash-and-mixed-trees
description: "A concurrent session ran git stash in openregister and swept up my uncommitted work; shared checkouts routinely hold two sessions' changes in one file"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-07-30T18:36:36.243Z
  hub: hub_git-safety
  visibility: public
---

Shared app checkouts in `apps-extra/` are worked on by **several sessions at
once**. Two things follow, both hit on 2026-07-30:

**1. My verified work vanished from the tree.** Another session ran `git stash`
(to pull/merge), which swept up MY 9 uncommitted files. `git status` showed a
clean tree and the code I had just live-verified was gone. Recovered with
`git stash list` → `git stash apply stash@{0}` (apply, not pop — keeps the
backup). 🔑 If files you edited are suddenly absent, check `git stash list`
BEFORE re-doing the work.

**Why:** re-run gates after recovering. My first `composer check:strict` "passed"
against the REVERTED tree — a green run that proved nothing.

**2. One file can hold two sessions' changes.** `src/manifest.json` carried my
dashboard work AND another session's menu-icon migration (which appeared and
then reverted within the same hour). So:

- **Stage explicit paths, never `git add -A`/`-u`** in a shared checkout, and
  read `git diff --cached --stat` before committing.
- **Do not `git checkout -b` in the shared checkout** ([[no-branch-switch]]).
  Instead: commit your paths on the current branch, then
  `git worktree add <dir> -b <branch> origin/development` and `git cherry-pick`
  your commit there. That yields a PR branch with ONE commit off development
  rather than dragging the other session's 9 in-flight commits along.
  (I pushed the wrong-based branch once; deleted it and redid it this way.)

**How to test PHP against the dev instance from a worktree**: the container
bind-mounts only the main checkout, so copy the changed files in, run phpunit /
phpcs / phpmd / phpstan there, then `git checkout --` them back. Works, and is
also the only way to exercise a cron job live (`occ background-job:execute <id>
--force-execute`).

Related: [[no-git-clean]] · [[parallel-agent-worktrees]] ·
[[canonical-repo-not-local-checkout]].
