---
name: screens-org-name-follows-the-template-only-where-tagged
description: "On /screens the chosen design system swaps the organisation name only in elements tagged data-sc-org (plus bare-name text since design-system #1141), using that design system's orgName; names inside sentences stay as drawn"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Ruben, 7 Nov 2026, expected the organisation name to change with the template; under Vaartveld College the boards still read "Gemeente Zuiddrecht". Only 5 of 235 boards tagged the name and the school and academy design systems had no `orgName`.

Fix design-system #1141: theme.js also swaps bare name text in headers, table cells, select options, breadcrumbs and links; a top-level `boardOrg` plus an `orgName` per example design system (Conduction and OpenProject have none and keep the drawn name). Sentences such as the "Gemeente Zuiddrecht is een voorbeeldgemeente" footer are not swapped (would break the English catalogue).

**How to apply:** a new board printing the organisation name on its own should tag it or rely on the theme.js swap; check by switching design systems.

Related: [[design-system-board-sources-five-traps]]
