---
name: a-menu-group-moved-by-menu-layout-loses-its-visibleif
description: "Relocating a menu group via learniq's menu-layout.json drops the group's visibleIf, and nc-vue 2.57 CnReportsPage ignores a card's visibleIf, so segment gates silently never run"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq, 2026-09-28 (fix #1125): five segment gates sat on groups relocated through `menu-layout.json`; the relocation dropped `visibleIf`, so primary schools still saw BPV, BSA, engagement and course-evaluation entries, and schools lost the whole Compliance menu. `CnReportsPage` (nextcloud-vue 2.57.1) also ignores a Reports card's `visibleIf`; learniq works around it with `reportCardGates.js` using the library's own evaluator.

`check:menu-role-gates` now rejects a gate on a relocated group, and the matrix test builds the real merged menu (against development it failed 7 of 14). A segment choice only counts when `setBy` is a real Nextcloud user (the demo register has fake `corporate` rows).

**Why:** nothing errors; the wrong item showing or hiding is the only sign.
**How to apply:** put `visibleIf` on the final merged location and test against the merged menu, not the raw manifest.

Related: [[routable-is-not-reachable]]
