---
name: a-sig-floor-goes-stale-when-the-scope-changes-after-it
description: A gate-123 SIG floor (.github/sig-floor.json) measured before a sigrid.yaml scope change can go red on development with no code at fault; rewrite the floor after any scope PR
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-scope-and-baselines
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-02T19:31:02.562Z
  visibility: public
---

On 2 Nov 2026, portaliq development went red on gate 123 (sig-floor). Three floored JS checks were "missed": params >=3, params >=7 and size >15. I blamed screens' pt-b4 integration (#1905) and was wrong; it moved the numbers by under 0.1 point. The real cause was #1870, which changed sigrid.yaml to exclude `woo/` (a compiled bundle of about 13,000 lines) and `.claude/` AFTER the floor had been written at debf1d9. The bundle had diluted the shares, so the floor recorded checks as met on a wider scope than the gate measures today. Screens fixed it forward in portaliq#1915.

The same day openregister#5349 (a scope PR) left a single Python file in scope, and two floored Python checks went red on development (fixed by #5401).

**Rule:** any PR that changes sigrid.yaml must also regenerate `.github/sig-floor.json` in the same PR, or straight after. To audit, compare the floor's `measured_at` with `git log -1 --format=%H -- sigrid.yaml`. Before blaming a code merge for a floor red, check whether the scope moved first.

Related: [[the-instrument-answers-about-something-adjacent]], [[dead-gates]].
