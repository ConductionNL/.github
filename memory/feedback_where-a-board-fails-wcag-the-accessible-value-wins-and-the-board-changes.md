---
name: where-a-board-fails-wcag-the-accessible-value-wins-and-the-board-changes
description: "Ruben 20-21 Oct 2026: when a drawn board fails WCAG AA (contrast or target size), the boards take the accessible value and live follows; never copy a failing board value into the product."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Decisions from the dossiq board-matching round (screens r19/r20):
- Button borders: #828a95 on boards AND live. It meets 3:1 on white, the grey page background, table headers, the selection band and switch backgrounds; the old live #8a929e passed only on white. Boards changed once in the shared colour setting (1,174 boards) plus 686 hard-coded greys; thematiq #1346 for the five Zuiddrecht-type themes; nc-vue #1813 for plain Nextcloud (board-look edges were 1.38:1).
- Switches: boards take a 36px target (238 switches on 126 boards), live unchanged.
- Text fields: every theme gets an input border of at least 3:1 (thematiq #1350; 14 themes darkened only as far as needed); the boards' header search field changed too.
- Status tags: per-colour theme text settings so every tint reaches 4.5:1 in light and dark mode (thematiq #1352, nc-vue #1817); "Weergave opslaan" text fixed in 24 themes.
- A board drawing white "14 d" on a 3.2:1 blue was not copied; a 2.59:1 "Actief" tag was replaced.
**Why:** WCAG AA is a standing rule; the boards are canon for layout, not for failing contrast.
**How to apply:** when a measured difference is a board value below 3:1 (UI edges, inputs) or 4.5:1 (text) or a target under 24px, change the board to the accessible value (design-system PR) and keep or fix live; check the colour against every surface it sits on, in plain Nextcloud and in each theme.

Related: [[the-drawn-boards-are-the-ui-canon]] [[verify-a-colour-against-every-surface-it-lands-on]] [[styling-fixes-must-also-work-in-regular-nextcloud-theming]]
