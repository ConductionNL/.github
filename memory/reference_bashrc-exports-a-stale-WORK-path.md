---
name: bashrc-exports-a-stale-WORK-path
description: "~/.bashrc line 135 exports WORK=<a deleted agent worktree>/scholiq; every shell inherits it, so a script that uses $WORK as its work dir writes into that dead path"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Found 1 Dec 2026: `~/.bashrc:135` has `export WORK=/home/rubenlinde/nextcloud-docker-dev/workspace/server/apps-extra/.claude/worktrees/agent-afcf1f567169f553e/scholiq`. That worktree no longer exists and is not registered. The local measuring agent's measure.sh read `$WORK` as its work dir, cloned design-system into the dead path, and the run failed; it cost about 30 minutes before the cause was found.
**How to apply:** never name a script variable `WORK` (or read it) without setting it first; use a specific name (`MEASURE_DIR`). Ruben may want the line removed from ~/.bashrc; do not edit his dotfiles without asking. Related: [[dev-environment]].
