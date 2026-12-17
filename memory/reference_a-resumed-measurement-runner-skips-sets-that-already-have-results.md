---
name: a-resumed-measurement-runner-skips-sets-that-already-have-results
description: "The screens measurement runners skip every set whose results directory already exists, so a resumed run silently keeps old or partial results from a different build."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

4 Nov 2026: r46b was stopped for standby partway through DQ-L6 and restarted that evening after window 9f. The runner skipped L1 to L5 (measured that morning on the 9e build) and also L6, which held only about 3 of 7 rows. The summary therefore mixed two builds and left L6 unmeasured; lq2 did the same for LQ-L1 and LQ-L2.
**Why:** the skip exists so a crashed run can resume, but it cannot tell a complete set from a partial one or a set from an older build.
**How to apply:** before relaunching a measurement after a window, move the old set directories aside (never delete them, see [[compdiff-runs-feed-the-screens-stats-page]]) or start a fresh run id. Do not edit a runner script while it runs: bash reads it as it goes. Report which sets came from which build.

Related: [[screens-board-look-round6]] [[compdiff-runs-feed-the-screens-stats-page]]
