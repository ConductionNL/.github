---
name: a-boolean-first-prop-type-casts-an-empty-string-to-true
description: "In Vue, a prop typed `[Boolean, String, ...]` with Boolean first turns '' into true, so nextcloud-vue CnCellRenderer drew a check mark in every empty text cell of every table."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 2026-10-21 (R20-ADMIN round 2), nextcloud-vue fix/cell-renderer-empty-string-is-not-true (first item of batch 22, PR #1829).
- Cause: `CnCellRenderer`'s `value` prop was typed `[Boolean, String, ...]`. Vue casts `''` to `true` when Boolean comes first. It was reported on one board (DqAfdelingen, a "Rollen" column) but hit every empty text cell in every table. Reproduced in jsdom with the live OCS payload.
- Same pattern fixed in CnSegmentedControl, CnChoiceCards and CnPropertyValueCell. Each of the four props carries a reasoned `vue/prefer-prop-type-boolean-first` disable, because that lint rule demands the buggy order.
- First met 17 Oct 2026 in CnSettingsField (L31), whose value prop now accepts any type.
**Why:** the lint rule pushes people toward the bug, and a unit test with non-empty values never shows it.
**How to apply:** for a prop that can legitimately be an empty string, put String before Boolean (or use a validator) and add a test with `''`. When a column shows a check mark for empty cells, look at prop typing before the data.

Related: [[ncvue-usemodel-kebab-listener-silently-dead]]
