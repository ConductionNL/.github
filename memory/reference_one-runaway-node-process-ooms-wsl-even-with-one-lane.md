---
name: one-runaway-node-process-ooms-wsl-even-with-one-lane
description: "Three WSL reboots on 2026-10-03 were each ONE node process at 10-20 GB (kernel log), not lane count; cutting lanes to one did not stop it. Cap node memory and time-box test runs."
metadata:
  node_type: memory
  type: reference
  originSessionId: cba7bd20-45b6-47b7-91a6-d15d3b41d193
  modified: 2026-10-03T11:05:15.847Z
  hub: dev-environment
  visibility: public
---

2026-10-03, portal-design programme: WSL rebooted at 11:19, 12:26 and 12:57. I blamed load and cut from 3 lanes to 2 to 1; the third reboot came with ONE lane running. `journalctl -k -b -1 | grep -i -E 'oom|Killed process'` showed the same thing each time: `global_oom`, one `node` process killed at anon-rss 10.9 GB, 9.9 GB and 20.2 GB, then poweroff.

CAUSE, confirmed by the lane afterwards: a node test compared two rendered DOM elements with `assert.equal(a, b)`. When the assertion FAILED (under a deliberate mutation), `assert` printed both values, and each element links up to the whole app, so the failure message grew to 10-20 GB. The unchanged suite ran in 0.9 s at 104 MB. Fix: `assert.ok(a === b)`, which prints nothing.

🔑 **Never `assert.equal`/`deepEqual` on DOM nodes, component instances or anything with a parent link.** Compare identity with `assert.ok(a === b)`. A red test must be cheap; this one was only dangerous when it failed, so green runs hid it.
🔑 **Read the kernel log after the FIRST reboot** ([[parallel-npm-builds-oom-kill-wsl]] already says so; I did it after the third). Lane count was the wrong lever.
🔑 **Every node test or build a lane runs gets a ceiling**: `NODE_OPTIONS=--max-old-space-size=2048` and `timeout 300 …`, so a runaway dies alone instead of taking the VM.
🔑 **No ad hoc mutation loops in a lane.** One mutation, one run, one restore, by hand; and `git status` must be clean before any commit, because a reboot leaves the mutant in the working tree.

**Sequel, 2026-10-05 07:33: the heap cap did not hold a production webpack build.** learniq `npm run build` on the :8091 recording instance hung 15 min in `TerserPlugin`, reached 6.8 GB anon-rss with `--max-old-space-size=4096` set, and the kernel OOM-killed it on a loop until WSL rebooted. Terser minifies in worker processes, and the heap cap bounds each worker separately, not the build.
🔑 **For an instance that only needs to run the app (a recording or a live check), build with `npm run dev`**: no minifier, no workers. Keep production builds for gates that need them, one at a time.

**Sequel 2026-10-05 07:36: the heap cap is NOT a ceiling for webpack.** The kernel OOM-killed a `webpack` at 6.8 GB RSS (47 GB virtual) although lanes were briefed `NODE_OPTIONS=--max-old-space-size=3072`. That flag bounds one V8 heap; webpack's worker children, native buffers and terser/thread-loader processes sit outside it. WSL went down and took a lane with no pushed commits.
🔑 **Run builds in a cgroup**: `systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 timeout 1200 npm run build`. A runaway is then killed inside its scope and the VM stays up (works without sudo here, verified).

Related: [[eight-lanes-on-one-repo-rebooted-wsl]], [[the-session-scratchpad-does-not-survive-a-wsl-restart]].
