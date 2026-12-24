---
name: a-strict-ref-that-resolves-does-not-say-the-row-is-specified
description: "A capability row whose requirement ref resolves under the strict tool can still cite a requirement that covers only part of the row; after 100% strict, a full re-read found 20-35% partial links (Nov 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

12 Nov 2026 every app read 100% strict-recorded, yet re-reading rows linked since 11 Nov found learniq 66/196 partial, dossiq 64/183, openregister 32/201 (full pass). The audit had sampled 40 rows per app and only those were fixed, so a verify lane per app re-read every row's WHEN/THEN (about 4,200 rows). That pass also found false "built" claims and board/spec contradictions no metric showed. A lane leaving 8 partial rows as "close enough" (opencatalogi) was sent back: relink or add the missing scenario.

**How to apply:** report strict % as "refs resolve", never as "the specs cover the capabilities"; call specs done only after every row has been read against its scenarios.

Related: [[board-groups-claimed-are-not-requirements-drawn]], [[fleet-capability-spec-closing-round-2026-11]]
