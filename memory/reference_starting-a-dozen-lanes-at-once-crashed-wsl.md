---
name: starting-a-dozen-lanes-at-once-crashed-wsl
description: "9 Oct 2026 WSL restarted three times in 13 minutes right after I resumed 9 lanes and started 4 more on a just-booted machine (load 65, 6 GB free); every restart killed all lanes and emptied the custom_apps mounts"
metadata:
  node_type: memory
  type: reference
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-09T21:48:17.353Z
  hub: ops-incidents
  visibility: public
---

On 9 Oct 2026 Ruben asked for "as many agents as you can". After a WSL crash I resumed 9 lanes and spawned 4 more within two minutes of boot. Load went to 65 with 6 GB of 24 GB available (all lanes ran `npm ci`, jest and builds at once, plus other sessions restarting). WSL then restarted three times between 15:23 and 15:36 (`journalctl --list-boots`); the boot logs show no oom-kill line, so the cause is likely the WSL VM itself hitting its memory limit, not the Linux OOM killer. Each restart stopped every agent and left the nextcloud container's custom_apps mounts empty ([[after-a-wsl-restart-custom-apps-mount-empty-and-status-reads-healthy]]).

**Why:** many cold lanes start their heaviest steps (dependency install, full jest with default workers = cores, builds) in the same minutes. The concurrency that is safe once lanes are spread out is not safe at start.

**How to apply:** after a crash, recover in waves: first the lanes that ran stably before (about 8), with jest/vitest `--maxWorkers=2` and Playwright `--workers=1` in every brief; start more only when a Monitor sees at least 10 GB available and load under 35 after five minutes. After every restart check `docker exec nextcloud ls custom_apps/<app>/appinfo/info.xml`, and `docker restart nextcloud` if empty (also fixes a dead :8080 port forward, http 000). Related: [[use-more-subagents-to-go-faster]].

**Sequel (10 Oct 00:20):** `--maxWorkers=2` per lane was not enough: five library lanes reached their pre-push full jest at the same time (about 1.5 GB each, plus builds), leaving 3 GB free with swap full and load 98. SIGSTOP does not free memory; I had to kill three runs by PID (warning the lanes first, so they would not read a killed run as failing tests). Fix: every brief prefixes full jest, builds and Playwright with `flock ~/memcap-work/screens/round6/heavy.lock` so only one heavy job runs at a time.

**Sequel 16 Oct 2026 21:34, the cause measured:** with ~22 lanes, heavy.sh at 5 slots and builders starting their own Chrome pixel runs, `journalctl -k -b -1` showed a global OOM: one webpack at 8 GB RSS, dockerd itself invoking the OOM killer, then WSL init failed. heavy.sh's free-memory check only ran at start, so several builds started under the threshold and then all grew. Fix that held: every heavy command runs via `systemd-run --user --scope --slice=heavy.slice -p MemoryMax=7G` (slice cap 14 GB, 3 slots, node heap 5 GB, start only with 8 GB free), and pixel diffs via tools/pixel.sh in a 4 GB pixel.slice, 2 at a time. A runaway now dies alone with exit 137. After any WSL crash: `journalctl -k -b -1 | grep -i oom` names the culprit.

**Tuning after the 16 Oct crash, 16-17 Oct 2026:** the 7 GB per-command cap killed big app builds (raised to 10 GB, later PER_CMD_MAX=8G). dossiq's build was killed twice at Terser 92%: Terser starts one worker per CPU core (13 here), each with its own copy of the bundle, so heavy commands now run under `taskset -c 0-5`; vitest likewise starts a ~760 MB worker per core, so heavy.sh sets VITEST_MAX_THREADS/FORKS=4. With every pool at its cap plus Docker the maxima exceeded the 24 GB box (2.7 GB free, swap two-thirds full), so the pools were sized to sum below RAM: heavy.slice 9 GB (MemoryHigh 8G) with 2 slots, live.slice 8 GB for one live build at a time (`tools/live-build.sh`, taskset 0-7), pixel.slice 3 GB. The memory watchdog alerts below 2.5 GB available or on a WSL-wide OOM; 4 GB gave false alarms once the pools fit. Kills inside a slice are the safeguard working: the owning lane reruns once.
