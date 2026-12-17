---
name: a-css-only-injection-on-older-component-markup-misreports
description: "Measuring a board with development's CSS injected into :8080 while it still runs older nc-vue component markup gives false numbers; update :8080 to the real build and measure once."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- DQ-SPACING's CSS-only re-measure (2026-10-22) put development's look-board CSS on nc-vue 2.125 markup: DqDashboard card insets read 47 against 23 although the real r23 run had them right. Boards also took 5 minutes each while :8080 was mid-update.
- A measurement round only counts when :8080 runs the code under test. The update script used for r24 (COMPDIFF/runs/r24/update-8080.sh): set system `appstoreenabled=false` first and check it took; stop if the mount is dirty or off `development`; record info.xml version, fast-forward, run LIVE-Dq/tools/build.sh (npm ci via live-build.sh only if the lockfile's nc-vue differs, then build, then stamp); `occ upgrade` only if the version changed; end with health.sh (stamp, dirty 0, api 200).
- r23 measured 2.125 while 2.126 and 24t1 were merged but unreleased, so worklists listed already-fixed items as open; check which nc-vue version the run measured before building.
**How to apply:** before turning a worklist into branches, confirm the measured :8080 stamp and nc-vue version contain the earlier fixes.

Related: [[compdiff-runs-feed-the-screens-stats-page]]
