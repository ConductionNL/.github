---
name: measure-a-dialog-board-in-the-boards-own-state
description: "A dialog board draws its fields filled in; shooting the live dialog with empty fields on one side but not the other flips verdicts (DqVolgendeStap read +1.73 WORSE, then 14.50 -> 12.70 PASS once both sides had the board's Reden and Dagen typed in, 18 Oct 2026)"
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-lies
  visibility: public
---

Screens round 14, 18 Oct 2026. DqVolgendeStap (the Opschorten dialog) measured 12.59 -> 14.32, "worse by 1.73", although the dialog was clearly closer to the board. The board draws a reason already typed in. The branch's dialog had the reason field inside the chosen row, so it showed as a large empty textarea. Measured with the board's Reden ("Wacht op machtiging van de verzoeker") and Dagen (14) typed on BOTH base and branch, it read 14.50 -> 12.70: PASS, layout match.

**How to apply:**
- For a dialog or form board, type the board's visible values into the live fields before the shot, identically on base and branch. LIVE-Dq has a lane-local `--fills` step (screens-diff-fill.mjs) for this.
- Never type values into one side only.
- Do not change product rules to fill a field the product does not have. Example: the board's return-date input on a suspension stays text.

Related: [[a-measuring-stub-can-be-the-bug-you-chase]], [[screens-match-count-reads-only-the-newest-row]], [[the-instrument-answers-about-something-adjacent]].
