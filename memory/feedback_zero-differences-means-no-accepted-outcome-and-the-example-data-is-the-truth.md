---
name: zero-differences-means-no-accepted-outcome-and-the-example-data-is-the-truth
description: "Ruben set the dossiq board run to 'zero differences' on 24 Oct 2026, so 'accepted difference' stopped being an outcome; every flag ends in code, data, tool, board or a real decision, and where boards and data disagree the example data wins."
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

24 Oct 2026, dossiq board run: Ruben answered the remaining-differences tally with "oke lets continue until we have zero differences". The rules went into R20/DQ-ZERO.md (decisions 1 to 11) and every lane brief.
- No flag may end as "accepted". Each one gets: (1) a code fix, (2) example data from the data lane, (3) a compdiff fix if the tool misread it, (4) a board change, or (5) a product decision, decided by the coordinator or put to Ruben with a recommendation.
- A board is changed (not the app) only when it contradicts the other boards, draws something no live page can show (two menus open, more pages than its rows allow), leaves out a feature users keep, or predates one of Ruben's decisions.
- Example data is the source for numbers, names, case numbers, teams and versions; boards draw that data. Never delete or shrink data to fit a board (DqZaaktypen kept 38 real case types; list boards show "20 van N" of the real list, not 8 seeded cases).
- When boards disagree with each other, count: the value most boards draw wins (dialog subtitle line height 1.5: 11 of 15 boards; 14px title line: 12 boards against 2). A lane may not reverse a counted decision on its own (DQ-L4 board PR #467 was closed).
- A 3 to 4.5px gap is a real difference under zero rules, not tool noise (re-measuring gave 0.0px drift); if the board is the odd one out against live and every other board, redraw the board.
**Why:** with "accepted" available, lanes parked flags every round and the count never reached zero.
**How to apply:** put these five outcomes and the counting rule in every board-lane brief; reject a triage line that says "accepted" or "next round".

Related: [[resolve-every-flag-before-measuring]] [[fix-deploy-then-measure-rounds]] [[the-drawn-boards-are-the-ui-canon]] [[app-chrome-buildiq-name-ai-chat-and-board-clashes]]
