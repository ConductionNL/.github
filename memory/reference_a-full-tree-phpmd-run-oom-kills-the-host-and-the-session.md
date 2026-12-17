---
name: a-full-tree-phpmd-run-oom-kills-the-host-and-the-session
description: 2026-09-01 — a subagent's full-tree PHPMD on openregister OOM-killed the WSL host twice; every background agent and watcher died with the Claude Code process and looked like a mysterious restart
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

# A full-tree PHPMD run OOM-kills the host, and the session with it

**What happened (2026-09-01, openregister flow-task-entity build):** the Claude Code
process "exited" twice within an hour while four background agents built flow specs.
Each restart orphaned every agent and watcher (no completion records). The cause was
only visible in one agent's own report: *"PHPMD, both rulesets, all of `lib/`: run per
subdirectory: one full-tree pass OOM-killed the host, twice."* `composer check:strict`
on openregister's `lib/` is a whole-tree PHPMD run.

**Why:** WSL2 memory is finite and PHPMD holds the whole AST set. The OOM killer takes
the biggest process, which is not necessarily PHPMD: it took the host session.

**How to apply:**
- Brief agents to run PHPMD per subdirectory (or with a memory cap) and never
  full-tree on openregister; cap PHPStan/Psalm at 2G.
- Never run two analyzer-heavy agents on the same host at once without staggering.
- When the process restarts "for no reason" while agents run analyzers, suspect OOM
  first: `dmesg | grep -i kill` or `journalctl -k` in WSL.
- Uncommitted agent work survives a restart on disk; brief agents to commit+push WIP
  early so nothing depends on the host staying up. Related: [[dev-environment]],
  [[human-workflows-on-or-flow]].
