---
name: compdiff-runs-feed-the-screens-stats-page
description: "round6/COMPDIFF/runs/* (even old rounds like r19b-r24, pq1, dd1) are inputs to design-system build_status.py; deleting them for disk silently drops boards (dd1 = 76 decidiq boards) from the /screens stats"
metadata:
  node_type: memory
  type: reference
  hub: hub_build-deps-e2e
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-29T12:10:26.493Z
  visibility: public
---

On 29 Oct 2026, with the disk at 231 MB, I deleted "superseded" measurement rounds in `~/memcap-work/screens/round6/COMPDIFF/runs/` (r17-r24, r19b, r20-partial, dd1, all, pq1, pq2) to save the :8080 database. They were not superseded: design-system `scripts/screens/build_status.py` rebuilds `preview/screens/build-status.json` from every run directory, and a board's LATEST run is whatever round last measured it. dd1 was still the latest run for 76 decidiq boards, so the next stats refresh would have dropped them. BOARD-SYNC caught it and rebuilt the directories from main's build-status.json (proven byte-identical apart from `generated`); the kit is in `R20/BOARD-SYNC/m/` (recon-runs/, recon.py, patch.py).

**How to apply:** never delete anything under `COMPDIFF/runs/` to free disk; free node_modules/vendor/caches or merged integration clones instead. If a run directory is lost, rebuild it from build-status.json with `R20/BOARD-SYNC/m/recon.py` before the next refresh.

Related: [[hub_build-deps-e2e]]
