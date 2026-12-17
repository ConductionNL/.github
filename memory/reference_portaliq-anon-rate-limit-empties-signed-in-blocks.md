---
name: portaliq-anon-rate-limit-empties-signed-in-blocks
description: "portaliq's collection endpoint had AnonRateLimit 60/min per IP and portal bearer sessions count as anonymous, so after 3-4 page loads every block rendered 'Geen items' from a 429; parallel checkers share one Docker IP"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found 2026-10-09 on the school portal proof runs. `ContributionController::collection` carried `#[AnonRateLimit(limit: 60, period: 60)]`; a signed-in page fires 15 to 21 collection calls, so after 3 or 4 page loads a minute every call got 429 and blocks showed "Geen items" with no error. Parallel check agents all come from the Docker host IP and eat each other's quota.

Fixed by portaliq #1433 (per-subject rate limit). On older builds, space signed-in screenshots about 65 s apart.

**How to apply:** an "empty block" finding may be a 429, not missing data; check the network log first.
