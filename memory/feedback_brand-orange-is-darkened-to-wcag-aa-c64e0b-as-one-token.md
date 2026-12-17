---
name: brand-orange-is-darkened-to-wcag-aa-c64e0b-as-one-token
description: "Ruben (26 Oct 2026) chose 'fix contrast properly' for the orange buttons: the board look uses #c64e0b, the brand orange darkened to WCAG AA, through one shared token in the boards and nc-vue, not the low-contrast #f36c21."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- White on #c64e0b is 4.67:1; it keeps the brand hue and was already Conduction's design-system accent. #f36c21 (the old brand orange) fails AA for white text.
- design-system #574 redrew all 972 orange squares on the boards through one shared colour token; nc-vue's board look switched in batch 24t2e. Two lane fixes that went back to #f36c21 were reverted.
**Why:** orange controls failed contrast; Ruben did not want the boards and live to agree on an inaccessible colour.
**How to apply:** use the shared token, never a literal orange hex, in boards and nc-vue; a board or fix that reintroduces #f36c21 for text-on-orange is a regression.

Related: [[the-drawn-boards-are-the-ui-canon]]
