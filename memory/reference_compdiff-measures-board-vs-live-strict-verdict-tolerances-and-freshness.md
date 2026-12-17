---
name: compdiff-measures-board-vs-live-strict-verdict-tolerances-and-freshness
description: "compdiff (design-system scripts/screens/compdiff) scores a live page against its board by a strict verdict.mjs MATCH, not by the lanes' flaggedComponents count; it has fixed tolerances, refuses stale board previews by content, and has spec options for offline, route-by-key and async cards."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-measurement-errors
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- **Where:** design-system `scripts/screens/compdiff`; the shared measuring clone is `~/memcap-work/screens/round6/COMPDIFF/ds-compdiff` (source `COMPDIFF/env.sh`), specs in `COMPDIFF/runs/<run>/specs.tsv`, lane runs in `R20/<lane>/m/<run>/`.
- **Tolerances (Oct 2026):** 2px for inset, gap and height, 0.5px for font, 8px for width; 3 to 4.5px counts as a real difference.
- **Two counts, only one is "zero":** `verdict.mjs` gives the strict MATCH (positions over 4px, missing or extra elements included). `flaggedComponents` is a smaller count. On 26 Oct 2026 the lanes reported r31 as ~237 flags and 25 clean boards; the strict count was 1,131 failing items and 0 matching boards. Report the strict number and say which one you quote.
- **Stale previews:** board PRs merged without rebuilt preview files made compdiff measure the OLD board (r30, 21 previews drifted). Since #506 compdiff refuses a board whose preview is older than its source; since #517 freshness is by CONTENT (`scripts/screens/board_fresh.py`), because a rebuild that produced identical bytes kept the old git time and 11 boards looked stale. Override: `--allow-stale-board`. A hand-edited preview is refused too: rebuild with build.py.
- **Spec options:** `{"offline":true}` step (#507, DqInspectie offline banner); route lookup by name instead of uuid such as `{task:key=...}`, `{task:title=...}` (#508), because ids change on every example-data refresh; async cards (Deck) are awaited since #563.
- **Measuring discipline:** each lane measures its boards one at a time; parallel board runs on :8080 made heights wobble and at load above ~60 logins time out.
- **What it is:** it pairs each board component with a live one and compares measured properties (width, height, insets, gaps, colours, font, radius, header actions); crops are evidence only, not a screenshot diff. Same boards measured hours apart drifted 0.0px.
- **Health probe** (`LIVE-Dq/tools/health.sh`) must ask for a list, not one object: a cleanup deleted the probed object and every lane stalled 30 minutes per board. Give each measuring lane its own browser connection.
- progress.html shows both units side by side; refresh with `collect_lane_runs.py <run> --lanes 'R20/DQ-L*/m/{run}' --out COMPDIFF/runs/<run>` then `build_status.py`.
**How to apply:** quote strict verdict counts to Ruben; before blaming the app for a board difference, check the preview is fresh and the spec opens the same record as the board.

Related: [[compdiff-runs-feed-the-screens-stats-page]] [[compdiff-exempt-only-collapses-marked-panels]] [[keep-screens-progress-page-updated]] [[design-system-board-sources-five-traps]] [[resolve-every-flag-before-measuring]] [[a-whitelisted-measurement-reports-silence-as-same]] [[browser-pool-shares-one-chrome]] [[screens-board-look-round6]]
