---
name: nextcloud-components-carry-hidden-margins-that-break-board-measurements
description: "NcSelect (4px bottom margin), NcNoteCard (15px scoped margin), NcTextArea (68px minimum), NcInputField (2px wrapper padding) and NcActions (rounds the focused li) each add space the boards do not draw, and a one-class override loses to the scoped rule."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Measured on :8080 by CSS injection, 27 Oct 2026 (r32/r33):
- Every NcSelect ends with a 4px bottom margin, so fields sit 16px apart while choice cards (no such margin) sat 12px under the previous block: add 4px under the cards (dossiq c78fc813d). The same margin made a help line sit 12px under a field instead of 6 (DqOverdragen +10.5).
- NcNoteCard's own 15px margin is scoped and loads later: `margin: 0` on one class loses (probed 15px); double the class (nc-vue 0caec8b99d, 8349f8a378).
- NcTextArea's 68px minimum height vs the boards' 58 to 76px; NcInputField's 2px wrapper padding made the Opschorten option 280.5 vs 274; NcActions rounds the focused item's `li`, so a radius alone made the extractor read the li not its button.
- A native date input renders per browser LANG, not `--lang` (compdiff Chrome needs a Dutch LANG: "28-10-2026, 10:00" vs "10/28/2026, 10:00 AM").
- A shared rule can be wrong: DQ-L4's "Markeer voor aandacht" 202px width (a470dd46f) was a misread of the boards (they stretch it to 254.3px); read board widths from several boards' JSON before shipping a shared rule, and expect a revert to cost a round.
**How to apply:** before building a spacing fix, inject the CSS on the live page and read the numbers; after any nc-vue bump re-measure NcSelect/NcNoteCard neighbours.
