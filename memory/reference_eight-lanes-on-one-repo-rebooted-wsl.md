---
name: eight-lanes-on-one-repo-rebooted-wsl
description: 2 Oct 2026, 8 parallel thematiq lanes (each running check:strict/phpunit/vitest/npm ci) plus other sessions coincided with WSL reboots that killed every agent and process
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---
On 2 Oct 2026 the thematiq issue programme ran 8 lanes (+ helpers) at once; the session restarted ~09:45 and WSL rebooted at 10:42 (`uptime -s`), killing every lane, every nohup'd gate run and the coordinator's merge batch, and wiping /tmp. The with-slot.sh limiter caps heavy commands at 3, but `npm ci`, chrome and ~10 claude processes run outside it, and the slot queue reached ~40 waiters.

**Why it matters:** a reboot costs every in-flight gate run (each 20-40 min under contention) and needs every lane re-briefed; nothing done between the last push and the reboot survives.
**How to apply:** run at most 3 lanes on one machine; tell lanes to open each PR as soon as its own gate is green (not batch at the end); after any restart check `uptime -s` to tell a WSL reboot from a Claude restart. Related: [[a-rate-limit-kills-subagents-mid-task]], [[the-session-scratchpad-does-not-survive-a-wsl-restart]].
