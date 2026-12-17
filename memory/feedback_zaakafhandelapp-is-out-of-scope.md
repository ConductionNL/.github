---
name: zaakafhandelapp-is-out-of-scope
description: Ruben 2026-09-26 - zaakafhandelapp is out of scope for fleet work; leave it out of sweeps even though CLAUDE.md's core list names it
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

zaakafhandelapp is out of scope. Do not include it in fleet-wide sweeps, dependency moves, or PR batches.

**Why:** Ruben said so on 2026-09-26, mid-way through the fleet dexie 4.4.6 move, after I had already merged zaakafhandelapp#721 (dexie pin 4.4.6, squash `cdac51b` on development). CLAUDE.md's "Core Apps (21)" list still names it, so the list alone would put it back in scope.

**How to apply:** when building a fleet list from CLAUDE.md or `gh repo list`, drop zaakafhandelapp unless Ruben names it. Related: [[an-app-that-leads-openregister-on-dexie-goes-dark]].
