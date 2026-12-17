---
name: pgrep-f-matches-the-shell-that-runs-it
description: "10 Oct 2026 a `pgrep -f \"occ upgrade\"` guard inside a bash -c command matched its own shell's command line, so \"upgrade already running\" was printed twice and :8080 stayed un-upgraded for an hour while lanes saw 503s"
metadata:
  node_type: memory
  type: reference
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-28T23:26:07.618Z
  hub: hub_ci-probe-design
  visibility: public
---

On 10 Oct 2026 I guarded `occ upgrade` with `pgrep -f "occ upgrade" >/dev/null && echo "already running" || docker exec ... occ upgrade`. Claude Code runs a Bash call as `bash -c '<the whole script>'`, so the script text, including the string "occ upgrade", is in that shell's own command line. `pgrep -f` matched it every time: the guard reported "upgrade already running" twice, no upgrade ran, and a Monitor using the same test ("no upgrade running but still needed") could never fire. :8080 kept `needsDbUpgrade: true` and the live lanes got 503s for about an hour.

**Why:** `pgrep -f` matches the full command line of every process, the caller's own shell included. A `| grep -v grep` filter does not help either, because the shell line is not a grep line.

**The opposite trap (29 Oct 2026):** anchoring the pattern too hard misses the process instead. My Monitor waited on `pgrep -f '^bash .*merge-check-h\.sh'` for a pq-b5h merge chain started as `../tools/merge-check-h.sh` (argv[0] was the script path, not `bash`), so it reported "CHAIN DONE" at once while the chain was alive. I told the integrator to finish, it started a second runner in the same clone, and the two overlapped. Before trusting "process gone", check what the pattern matches while the process is known to be alive (`pgrep -af <looser pattern>`), or wait on the PID itself (`while [ -e /proc/<pid> ]`).

**How to apply:** test for a process where its own command line cannot contain the pattern: inside the container (`docker exec nextcloud ps -eo args | grep -q '^php occ upgrade'`), or with a pattern anchored to the binary (`pgrep -x`, `pgrep -f '^php occ upgrade'`), or by excluding `$$` and its parents. Any "already running" answer that blocks an action deserves one look at what it matched (`pgrep -af`). Same family: [[the-instrument-answers-about-something-adjacent]].

**Again on 16 Nov 2026:** the watcher's `pgrep -f bin/continuous.sh` reported the merge runner "up" for about 25 minutes after its loop had ended (09:39 UTC, nothing to do), because the check's own `bash -c` command line contains the pattern. Half the fleet sat without a lander meanwhile. Use `ps -eo pid,args | awk '$2=="bash" && $3=="bin/continuous.sh"'` (match argv fields, not the whole line) in every liveness check, including cron prompts.

Again on 24 Nov 2026: my own ~/sig-lanes/film-recording.sh used an unanchored `pgrep -f "demo-movie/record/record.js"`; another session's waiter shell matched it, so the guard reported a take that was not running and a lane skipped 68 of 85 boards. Fixed with `pgrep -f '^node [^ ]*demo-movie/record/record\.js'`. Anchor every pgrep -f you write, including in helpers for other lanes.
