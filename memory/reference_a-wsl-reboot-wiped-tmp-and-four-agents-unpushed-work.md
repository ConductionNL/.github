---
name: a-wsl-reboot-wiped-tmp-and-four-agents-unpushed-work
description: "The Claude scratchpad lives under /tmp; a WSL reboot on 2026-09-08 wiped it, killing four fleet subagents' clones and my own unpushed openregister branch. Work in /home/rubenlinde/memcap-work (or any persistent dir) and push a branch the moment it is committed."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 267eb13e-c2e5-4717-bae0-2b9c91a967f9
  modified: 2026-09-08T07:29:01.768Z
  hub: dev-environment
  visibility: public
---

**What happened (2026-09-08, ~09:20).** Mid-command (exit 137, SIGKILL) the whole WSL VM restarted (`uptime` 2 min). Everything under `/tmp/claude-1000/.../scratchpad` was gone: the openregister clone with an unpushed branch (composer memory flags, revived sniff test, eight edited background jobs), the .github clone, and four running subagents' fleet clones. `gh pr list --head fix/unit-tests-memory-cap` on all 20 repos: nothing had reached GitHub. About 40 minutes of four agents' work, plus mine, redone from scratch.

**Why:** the scratchpad directory is session-specific AND tmpfs-like across a VM restart. Subagents inherit that path. A branch that exists only in a /tmp clone is one reboot away from not existing. Suspected trigger: four agents each copying vendor/, running phpunit and psalm, on a 24 GB VM that was already at 88% with page cache.

**How to apply:**
- Long or multi-agent work goes in a persistent dir under `$HOME` (e.g. `/home/rubenlinde/memcap-work/<repo>`), never the scratchpad.
- Push the branch right after the commit; amend + `--force-with-lease` if verification demands a change. A PR can be opened later; the push is the backup.
- In agent briefs, write the memory discipline down: one phpunit at a time, no psalm+phpmd concurrently, `-d memory_limit=2G` on any direct `php`.
- After any suspected reboot: `uptime`, then `ls` the work dir, then check GitHub for pushed branches before assuming anything landed.
See [[a-half-booted-test-bootstrap-autowires-a-di-cycle-until-ram-runs-out]].
