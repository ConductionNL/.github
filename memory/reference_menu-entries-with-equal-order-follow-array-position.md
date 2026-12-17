---
name: menu-entries-with-equal-order-follow-array-position
description: "Sibling manifest menu entries with the same order are placed by array position (stable sort), so splitting a manifest into fragments silently reshuffled learniq's nav; only a pixel diff caught it"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq, about 2026-09-29: CnAppNav's `byManifestOrder` is a stable sort, so ties keep array position. Splitting the manifest into fragments changed array positions and reshuffled the nav (2.27% pixel diff). A verification that sorts by `order` cannot see it.

Fix learniq #1480: every sibling gets a distinct `order`; `tests/unit-js/menuOrderUnique.test.mjs` fails on any tie.

**How to apply:** when restructuring a manifest, give siblings unique orders first.
