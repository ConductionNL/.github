---
name: screens-match-count-reads-only-the-newest-row
description: "The /screens and progress-tracker match count reads only each board's NEWEST inventory row and counts it when its notes start with 'layout match'; batch rounds that write relative verdicts (PASS better, smoke) as the newest row silently drop boards from the count (18 Oct 2026: 17 -> 14 while ~20 boards improved)"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-lies
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-18T09:25:13.291Z
  visibility: public
---

Screens round 13, 18 Oct 2026. Ruben asked whether more screens matched. The tracker said 14 of 75, down from 17 in the morning, although batch 3 had moved about 20 dossiq boards closer to their drawings (DqDocumentGenereren 24 -> 9.6, DqLakken 12 -> 5.2).

The cause is how the count reads the data. `progress/gen.py` and design-system `scripts/screens/build_status.py` take the newest row per board from the INV-* and LIVE-* inventory.tsv files. A board counts as matching only when that row's notes start with "layout match" (startswith, because "not yet layout match" once overcounted pipelinq). LIVE-Dq's batch rounds write relative verdicts ("PASS (better)", "PASS (equal)", "INT-3 smoke") as the newest row. Those say a branch improved, not whether the page now matches, so a board marked "layout match" earlier drops out of the count.

**How to apply:**
- A falling match count during batch rounds is not a regression until checked.
- After each merged batch, have the measuring lane write one absolute row per board whose notes start with "layout match: ..." or "no layout match: ...". That is the only kind of row the count can read.
- When reporting progress, give both numbers: boards at layout match, and boards improved by measured mismatch.

Related: [[the-instrument-answers-about-something-adjacent]], [[screens-components-on-board-vs-in-app]].

**Two more ways the count lied, 17 Oct 2026:** (1) design-system's /screens status script accepted only the statuses built, partial and missing, so it silently dropped every LIVE-Dq row with status `measured`; for a day the gallery showed the old inventory ("0 van 40 schermen kloppen") while 19 dossiq boards matched. Fixed in design-system #265, which also added a colour legend (green matches, blue built but layout differs, orange partly built, red missing, grey not measured). (2) A development baseline writes numbers without a layout verdict; `progress/gen.py` let those rows overwrite each board's last verdict and dropped dossiq from 19 to 0 locally. The tracker now skips baseline rows. **How to apply:** when a new row kind or status value appears in the inventory, check both readers (gen.py and build_status) accept it before publishing, and compare the published count with a hand count of a few boards.
