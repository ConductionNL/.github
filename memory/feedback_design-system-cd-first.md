---
name: design-system-cd-first
description: Always cd into the design-system submodule before staging/committing work there. The parent apps-extra repo is itself a working tree with hundreds of pending changes (worktrees, screenshots, app-versions submodule moves), so a `git add -A` from the parent will sweep all of them into one commit.
originSessionId: 02c2ce6f-5d8d-4e07-b73d-b7565df38682
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---
When working in `design-system/`, every git command (status, add, commit, push) must be run from inside the submodule, not from the parent `apps-extra/` directory. The parent has many pre-existing dirty paths (`.claude/worktrees/*`, `.playwright-mcp/*`, embedded git repos like `app-versions`, `shillinq`, plus modified submodules), and `git add -A` from there produces ~550-file commits onto whatever branch the parent happens to be on (most recently `chore/phpstan-phpunit-screenshots`), which is never what you want.

**Why:** I made this mistake twice in one session — both times I had to `git reset HEAD~1` on the parent and re-run the commit from inside `design-system/`. The push didn't fire (no upstream set on the parent branch), but it polluted local history and wasted minutes.

**How to apply:**
- Before every `git add` / `git commit` / `git push` for design-system work, run `cd /home/rubenlinde/nextcloud-docker-dev/workspace/server/apps-extra/design-system` (or chain it: `cd design-system && git ...`).
- Verify with `pwd` or `git rev-parse --show-toplevel` if the chain is long.
- If a previous bash command included `cd design-system`, the next bash command starts back in the parent (each Bash call is a fresh shell). Always re-cd, or chain commands with `&&` in a single Bash invocation.
- If you do slip and commit on the parent: `git reset HEAD~1` (mixed reset) safely undoes it locally without losing the working-tree changes.
