---
name: no-git-clean
description: git clean destroys untracked files created by other agents running in parallel — lost 28 OpenRegister specs
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

NEVER use `git clean -fd` or `git checkout -- .` on submodule repos when multiple agents are running in parallel or have recently written files.

**Why:** On 2026-03-16, a git clean on the openregister repo destroyed 28 newly created OpenSpec files that agents had just written. The specs were untracked (new files) and git clean removed them all. Had to recreate them from scratch.

**How to apply:** When committing changes across submodules:
1. Never use `git clean` — it destroys untracked files from other agents
2. Never use `git checkout -- .` broadly — it reverts tracked file changes
3. Instead: `git stash --keep-index` or just `git add` the specific files you want
4. If merge conflicts occur from stash pop, abort the stash (`git stash drop`) and work on a clean branch without stashing
5. Prefer: create branch first, then add specific files by path, never reset the whole tree
