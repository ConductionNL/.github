---
name: dashboard-grid-floats-by-default-so-size-to-content-leaves-empty-bands
description: "nc-vue dashboards float by default (gridFloat true), so a card set to sizeToContent keeps its row and leaves an empty band; set gridFloat false so cards close up."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found by R22-DASH on 2026-10-22 while fixing five dossiq dashboards (DqMijnWerk, DqMijnTeam, DqDagAfsluiten, DqProcesanalyse, DqTermijnen):
- `gridFloat: true` keeps every card on its row, so even cards with `sizeToContent` leave gaps below them. Only the Dashboard page had `gridFloat: false`.
- A chart takes its height from its cell (`gs-h`, 4 rows = 296px), not from content, so charts keep a fixed row count.
- `gridSideColumn: { width, from? }` (not `sideColumn`, which detail pages use for an array) plus per-entry `track: "main" | "side"` gives a fixed pixel side column; only tracked entries follow it.
**How to apply:** for a dashboard page whose cards should hug content, set `gridFloat: false` and `sizeToContent`; use `gridSideColumn` for a fixed-width right column.

Related: [[ncvue-dashboard-widget-tree-shake-and-chunk-css]]
