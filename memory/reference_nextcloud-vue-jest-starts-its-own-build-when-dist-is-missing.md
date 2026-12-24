---
name: nextcloud-vue-jest-starts-its-own-build-when-dist-is-missing
description: "In nextcloud-vue one jest test triggers a full library build when dist/ is absent, a hidden second build that doubled memory per lane during the October 2026 WSL crashes."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found by library lane G2 on 10 Oct 2026, while five nextcloud-vue lanes ran their pre-push suites and WSL kept running out of memory: one jest test in nextcloud-vue builds the library itself when `dist/` does not exist. A lane that runs jest in a fresh clone therefore runs two heavy jobs (jest plus a hidden full build of about 1.5 GB) inside one slot of the heavy-job limiter.
**How to apply:** in a nextcloud-vue clone, run the build before jest (both inside the same `heavy.sh` slot), so the test finds `dist/` and does not build again. Count a fresh-clone jest run as two heavy jobs when sizing lanes.

Related: [[starting-a-dozen-lanes-at-once-crashed-wsl]] [[screens-board-look-round6]]
