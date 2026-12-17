---
name: capability-matrix-cells-carry-release-status
description: "Ruben, Oct 2026: capability matrix cells carry a status (production, build, development, requested, denied, roadmap) beside the rating, and a separate unknowable state keeps can't-be-known apart from not-yet-read"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e9dc2ccf-5bea-4b80-8a5d-ab7a44a62bfc.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Ruben, Woo round 1 (Oct 2026): "we should set status on features and capabilities, like production, build, under development, requested, denied and roadmap so that we can correctly log wishes from issues. features requests denied by other apps might be interesting for us."

Implemented in `market-intelligence` `tools/rows.py` as an optional fourth field: production/build/development allowed on yes or partial; roadmap/requested/denied on no or unknowable. He also chose an **unknowable** rating: someone tried and it cannot be settled from public sources (with a written reason). **Unscored** means nobody read the cell yet (backlog). A column is complete when every cell is scored or unknowable.

**Why:** code on `development` is not what a customer can install. In Oct 2026, 48 of our 173 yes cells were built but unreleased (store stuck at 2.1.0, certificates revoked), while GPP had 9; scoring us on main and GPP on its release tilted the comparison.
**How to apply:** score every column on the same basis (rating = what the code can do, status = can an organisation install it, checked against the store or release tag). Show "yes in production" in standings. Never use unknowable as an escape hatch: a missing capability is `no`, an untried cell stays blank.

Related: [[competitor-analysis-covers-every-competitor-capability]] a private note
