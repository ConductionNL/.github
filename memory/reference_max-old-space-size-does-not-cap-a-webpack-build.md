---
name: max-old-space-size-does-not-cap-a-webpack-build
description: "A buildiq webpack run with --max-old-space-size=2048 still reached 5 GB resident and was the largest process when WSL went down on 6 Nov 2026; the flag caps the V8 heap, not the process, and heavy.sh only gates the start"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-11-06T17:01:55.858Z
  visibility: public
---

On 6 Nov 2026 a live-pass lane built buildiq with `NODE_OPTIONS=--max-old-space-size=2048` through `heavy.sh`. Uncapped, the same build had reached 9.5 GB. With the cap it still held 5.0 GB of 20.7 GB resident at the global OOM, and other `node` processes held 9.5-9.9 GB. The kernel killed a chrome, then the webpack, and WSL went down at 17:09. Evidence: `~/memcap-work/build-all/coverage/live-pass/crash-kernel.log`.

**Why:** `--max-old-space-size` limits the V8 old-generation heap, not the process's total memory (buffers, workers and native memory come on top). `heavy.sh` checks memory only before it starts a job, so several jobs that pass the check can still add up to too much.

**How to apply:** treat a Vue app's production webpack as 5-10 GB, not 2 GB. Before starting one in a lane, check `free -g` for at least that much available and look at what else runs. To verify a lane's work live, prefer a development-mode build or an existing artefact over a full production bundle. Peers can see this box's memory too: act at once on a peer's memory warning and kill by PID ([[pkill-by-name-kills-other-sessions-runs]]). Related: [[a-reused-clone-tests-against-a-stale-node-modules]].
