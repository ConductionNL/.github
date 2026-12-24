---
name: compdiff-networkidle-wait-ate-232-seconds-per-board
description: "The COMPDIFF measuring tool waited for networkidle with a 240 s timeout and Nextcloud never goes idle, so each board cost 4 to 5 minutes; waiting for load, no in-flight requests and a still layout cut it to under 1 minute."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

design-system PR #362 (22 Oct 2026, `perf/compdiff-faster-runs`), measured on :8080 as pieter:
- Cause: `networkidle` with a 240 s timeout; Nextcloud keeps polling (user status, notifications), so the wait ran its full ~232 s on most pages. Login added 26 to 46 s, a fixed settle 8 s, the real extract/compare/screenshot only about 5 s.
- Fix: open at the load event, wait until no request is in flight (long polls aside) and layout held still for 1.5 s (max 30 s); log in once per batch and reuse it; `COMPDIFF_SLOTS` (default 2). DqZaak 278 s to 42 s with identical findings; a 71-board run about 2 h to about 30 min.
- Three parallel slots were not worth it: the live instance is the limit (each board slowed to ~80 s).
- Under load the :8080 login page itself times out (30 s on the password step); a board that errors that way and re-runs paired only 2 of 10 components, so treat its count as suspect.
**How to apply:** never use networkidle against a Nextcloud page; a board that times out on login is a re-measure, not a result.

Related: [[compdiff-runs-feed-the-screens-stats-page]]
