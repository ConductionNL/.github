---
name: parallel-npm-builds-oom-kill-wsl
description: Four agents each running npm ci + a webpack production build OOM-killed WSL (24 GB) twice on 2026-09-27; a serial script with a capped heap finished the same 12 apps in 32 minutes
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

2026-09-27, the nc-vue 2.57.1 fleet sweep. Four Opus lanes, 3-4 apps each, every app doing `npx npm@11 ci` + `npm run build`. WSL died twice in a few hours; after the second the kernel log said it plainly: `npm ci invoked oom-killer` ... `global_oom` (`journalctl -k -b -1`), with `.wslconfig` memory=24GB. Other sessions' lanes were building at the same time, so the budget is the MACHINE's, not mine. Across both crashes the four lanes produced 3 PRs.

Then ONE detached script (`setsid nohup`, logs under `~/memcap-work/ncv-sweep/`, `NODE_OPTIONS=--max-old-space-size=6144`) did the remaining 12 apps serially in **32 minutes, zero failures**: bump lock, `npm ci`, build, grep chunks, tests, commit, push, PR, then `rm -rf node_modules`.

🔑 **Mechanical per-app work across many repos: a serial script beats parallel agents.** Agents add a model turn around every slow step and multiply peak memory; the script does neither.
🔑 **After a WSL crash, check the kernel log BEFORE relaunching** (`journalctl -k -b -1 | grep -i oom`). Relaunching the same shape reproduces the crash.
🔑 `setsid nohup` survived an account switch mid-run; a Bash `run_in_background` task would not have.

Related: [[a-rate-limit-kills-subagents-mid-task]], [[the-session-scratchpad-does-not-survive-a-wsl-restart]].


**Addition 2026-09-29 19:38:** it happened a third time, with build slots in place. 13 lanes, 5 slots, one webpack at 6.8 GB anon-rss. Slots alone do not bound memory, because lanes also run vitest, psalm and phpunit outside them. The rule that held all night was 8 lanes. Now: 3 slots, a 9 GB available-memory floor before any heavy command starts, and at most 10 lanes.

**2026-11-22: five WSL crashes in one day** with 6-9 lanes running: a launchpad webpack build alone takes 11-14 GB, and two lanes building next to Playwright Chrome (3 GB each) tipped the 24 GB box. Fix that held afterwards: one box-wide lock, `~/sig-lanes/heavy.sh <cmd>` (flock on ~/sig-lanes/HEAVY.lock, NODE_OPTIONS=--max-old-space-size=8192), mandatory in every brief for npm ci, builds, full vitest/jest, check:strict, Playwright and screenshot batches, plus a cap of 4 lanes. Also C: was 98% and / had 12 GB free; see [[parallel-du-over-home-crashed-wsl]] (do not run du over ~).

**2026-11-23 06:25, crash #7:** a lane ran `json.load` on a full webpack `--json` stats file of openregister (8.7 GB on disk, two of them = 18 GB disk) and python grew to 17 GB. Never write or load full webpack stats for big apps: use slim stats (chunk sizes, module names and sizes) or stream them. Since then heavy.sh runs every job in a `systemd-run --user --scope -p MemoryMax=…` (default 15G, HEAVY_MAX_GB) with no swap, so a runaway is killed alone instead of WSL; tested.
