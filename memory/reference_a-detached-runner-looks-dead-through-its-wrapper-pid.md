---
name: a-detached-runner-looks-dead-through-its-wrapper-pid
description: "A run launched with setsid/nohup reports the WRAPPER's PID; that shell exits at once, so `kill -0 <pid>` says dead while the real runner keeps measuring — and a \"rerun\" then doubles the work"
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-runs-that-never-ran
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-22T07:50:56.639Z
  visibility: public
---

22 Oct, COMPDIFF r23: R23-MEASURE launched `run.sh` detached and recorded PID 88409. That was the launch shell, which exited immediately; the real `run.sh` was 88475. A liveness check on 88409 plus a slow `results.jsonl` (21/71, written one board at a time) read as "runner died", so it relaunched 50 boards on top of a live run. My own Monitor made the same mistake twice (88409, then a rerun wrapper).

**How to apply:** find the runner by what it is, not by the PID a launcher printed: `ps -eo pid,ppid,etime,args | grep 'runs/<run>/run.sh'`, then watch that PID with `ps -p`. Never call a run dead from a result count. Before any relaunch, `ps` for the run directory; stop duplicates by PID tree, never by name ([[pkill-by-name-kills-other-sessions-runs]]).
