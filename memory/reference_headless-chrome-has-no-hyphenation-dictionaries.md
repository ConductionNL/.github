---
name: headless-chrome-has-no-hyphenation-dictionaries
description: "The headless Chrome used for board previews and compdiff on this box has no hyphenation dictionaries, so `hyphens: auto` on Dutch text shows a hard break in previews and measurements while a desktop browser hyphenates correctly."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

26 Oct 2026, design-system #510 (DqFilterBeheren/DqFilterInMenu fitted to a 760px column): long Dutch words were first broken with no hyphen ("Parkeervergu / nningen"); the fix used `hyphens: auto` with `lang="nl"` in both the board and the nc-vue table, which should render "Parkeer-/vergunningen".
- The board previews and the compdiff measurements still showed the hard break, because the local headless Chrome ships without hyphenation dictionaries.
- 30 Oct 2026 TOOL-5 tried a persistent profile, copied hyph-nl dictionaries and enabled component update (headless Chrome 151): still no hyphenation. Log mid-word breaks as a TOOL item; a CSS fix keeping words whole ran about 55px past the item and was reverted.
**How to apply:** do not judge hyphenation from a headless screenshot or a compdiff crop on this box; check it in a desktop Chrome or Firefox on identity.conduction.nl. Keep hard breaks (`overflow-wrap: anywhere`) only for ids and codes.
