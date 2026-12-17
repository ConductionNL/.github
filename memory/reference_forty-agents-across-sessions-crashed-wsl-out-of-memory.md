---
name: forty-agents-across-sessions-crashed-wsl-out-of-memory
description: "On 31 Oct/1 Nov 2026 three sessions each running \"max agents\" (~40 subagents total) exhausted the laptop's 23 GB RAM; the OOM killer took node builds, then WSL crashed"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-11-01T06:26:30.251Z
  visibility: public
---

31 Oct 23:00 to 1 Nov: the SIG audit session ran 20 lanes, the build-all coverage coordinator 14, and the screens coordinator about 6, while a :8080 window ran npm builds. Load sat at 85-170, MemAvailable hit 0-2 GB, `dmesg` showed "Out of memory: Killed process … (node)" (portaliq's webpack build in window 8w died with "Terminated"), and later WSL itself crashed. All agents and background runs were lost.

**Why:** Ruben's cap of 20 agents was applied per session, but all sessions share one 23 GB WSL VM. Each lane's vitest/jest/phpunit/webpack run costs 1-3 GB.

**How to apply:**
- Before adding lanes, check the whole box: `free -g`, `uptime`, and `ListAgents` peer sessions; ask peers how many agents they run. Treat ~20 agents as the total for the machine, not per session.
- Run heavy steps (integrator check:strict/full vitest, :8080 windows with npm builds) one at a time; gate them on load < 40 AND MemAvailable >= 6 GB.
- A window's build killed with "Terminated" and an OOM line in dmesg is memory, not code: wait for memory, then rerun.
- Related: [[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]], [[use-more-subagents-to-go-faster]].
- **Second OOM, 1 Nov 12:34**, with the gate in place: screens at 6 agents and SIG at 13-14 (19-20 total). My lanes' gate logs show them WAITING at 2-3 GB free, so the memory went into already-running jobs (SIG reviewers plus PHPUnit/jest in flight), not into new starts. After it, SIG and screens agreed on 16 total (10 + 6). A start gate alone doesn't cap memory: count the running heavy jobs too, not only the agents.

**13 Dec 2026, it happened again:**
- WSL went down at 09:16 after 16 global OOM kills since 20:48 the night before. In the last OOM report, 31 node processes held ~16 GB of 24 GB (the largest single ones 3.9, 2.6 and 2.1 GB: test runners or webpack builds), next to 11 Claude Code sessions (~2 GB), 17 Docker containers and only 4 GB of swap. The OOM killer took Chrome (the shared browser service) and node, and initd itself invoked it, which is how WSL dies.
- Two user-level fixes were BLOCKED by the auto-mode classifier as system changes needing Ruben's approval: a user systemd "mem-guard" that stops the largest node/chrome/php process before the kernel OOM, and `NODE_OPTIONS=--max-old-space-size=4096` in ~/.profile.
- Ruben's answer: move all coordinator work to cloud lanes. The coordinator, merge, refresh, perf and coverage-measure lanes run on a worker account; the laptop keeps only relay duty.

Related: [[one-runaway-node-process-ooms-wsl-even-with-one-lane]]

**Recurred 12/13 Dec 2026** (23:41, 00:01, 09:08, 09:12): overnight local lanes ran vitest/jest worker pools (one ~3.9 GB runner + ~8 workers of 650-960 MB) and Playwright Chromium in parallel; 21 GB anon + 4 GB swap full, WSL init stalled and the VM restarted. **Guard installed (Ruben approved 13 Dec):** `~/.local/bin/mem-guard.sh` run every 5 s by user unit `mem-guard.timer`; below 2.5 GB MemAvailable+SwapFree it SIGTERMs the largest test/build runner (never VS Code server, claude, playwright-mcp) and logs to `~/.local/state/mem-guard.log`. Two traps hit while building it: a `while … sleep` loop is refused by the block-polling hook even inside a script file (hence the timer), and `ps | grep RUNNERS` picks its own grep as the victim (filter with awk excluding `$$`, grep, awk, ps). A second session installed a loop guard under the same name at the same moment: check `ps | grep mem-guard` before reinstalling.
