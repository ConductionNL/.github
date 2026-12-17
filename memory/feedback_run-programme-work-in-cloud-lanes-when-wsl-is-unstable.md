---
name: run-programme-work-in-cloud-lanes-when-wsl-is-unstable
description: "Ruben 13 Dec 2026: WSL kept crashing; all lane work must run as cloud routines (RemoteTrigger), not local subagents; the coordinator only creates routines, reviews and merges"
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

Ruben, 13 Dec 2026, after WSL crashed twice in one night and killed six local lanes: "make sure all your work runs in cloud lanes so you aren't hindered by this problem".

**Why:** local subagents die with WSL (and with account switches); cloud routines keep running and push their branches to GitHub.

**How to apply:** create one routine per lane from the main session (`RemoteTrigger create`, the account's own environment, model opus, rules INLINE in the prompt per [[cloud-lane-rules-must-be-in-the-routine-prompt]], one source repo per routine because a cloud session can only push to its own source), fire it with `run`, and give it a daily cron as a retry. Lanes push every step and open the PR via `gh api .../pulls` (GraphQL is unavailable in the cloud); the coordinator verifies and merges ([[this-session-merges-for-the-cloud-lanes]]) and disables a finished lane's routine. Each create/run response is ~15 KB, so batch them and keep briefs compact. Ledger for the environments programme: `~/memcap-work/environments/STATE.md`. Related: [[cloud-lane-learnings-24-nov-2026]], [[environments-programme]].

**Cause, diagnosed on 13 Dec 08:15Z.** The WSL kernel stayed up (uptime 18 h), but the Ubuntu distro went down uncleanly and restarted: "journal corrupted or uncleanly shut down", "/sbin/init failed to start within 10000ms", Docker not back. Two pressures:
- **C: is full:** 21 GB free of 952 GB. The Ubuntu `ext4.vhdx` is 510 GB and Docker Desktop's `docker_data.vhdx` is 190 GB, both on C:. Linux's `/` is at 95%, and every write that grows the vhdx needs space on C:.
- **Memory:** `.wslconfig` gives WSL 24 GB of the laptop's 32 GB, and Windows had only 5 GB free. The global OOM killer fired 4 times on 12 Dec around 22:10-22:19Z (Chrome and the playwright-mcp node).

The real fix is on Windows: free C: (prune Docker, delete old clones, then compact or sparse the vhdx with `wsl --manage <distro> --set-sparse true` after `wsl --shutdown`), and perhaps memory=20GB. All of it needs Ruben or a shutdown.

**Benchmark lane:** the checker coordinator's measurements run as routine `bench-d1` (trig_0135WyFJd1J6Lrc51zzNGgMG, hourly at :37, on a worker account). It reads MEASURE REQUEST and MEASURE PLEASE lines on `sig-pipeline/state`, dispatches benchmark.yml on the fork, and writes results to the fork's `coordination` branch (BENCH-LOG.md, BENCH-RESULTS.md); the queue gets pointer lines only, never figures. Runner code changes stay with the local coordinator.

**Superseded the same day (13 Dec, about 09:30Z): the worker pool replaces own routines.** After Ruben's HALT and reorganisation, nobody creates routines any more. Work runs as rows in `accounts/LANES.tsv` (prompt file in `app-lanes/prompts/`) on `sig-pipeline/state`, picked up by pool workers on worker accounts (`accounts/WORKER.md`, `ROSTER.md`, `USAGE.md`). The checker's lanes are:
- `bench`: `app-lanes/prompts/moved/bench.md`, the former bench-d1. Its STEP 0 asks `add_repo` push access to rubenvdlinde/CommonGroundChecker.
- `bench-fleet`: priority 20, a one-off fleet run that writes FLEET-<date>.md on the fork's `coordination` branch for Ruben's grade review.

Local sessions do only coordination and laptop-bound work.
