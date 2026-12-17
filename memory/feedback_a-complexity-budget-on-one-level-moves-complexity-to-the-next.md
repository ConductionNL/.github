---
name: a-complexity-budget-on-one-level-moves-complexity-to-the-next
description: "The dossiq nav budget held while case-page tabs and header actions grew unchecked (Sep 2026); budget every level of affordance, not only the menu"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Round 2 (8-9 Sep 2026): main navigation held at 4 to 5 entries under the ADR-097 budget of 4 to 6. Meanwhile, on the case page:
- tabs went from 10 to 14 (the placement work had asked for 6);
- header actions went from 1 to 12, 11 of them landing on one day;
- total affordances went from 17 to 32.

Nothing counted those levels. This is Ruben's round-1 warning (functionality made too concrete) recurring one level down. Via AskUserQuestion Ruben chose "Target 6, merge aggressively". The fold to 6 (dossiq #2031) found 4 of 14 tabs duplicated sidebar tabs on the same page; the claimed upstream blocker "a tab cannot hold several widgets" did not exist. Of 12 header actions one duplicated a button below it. A header-action ratchet was added, warning-only first.

**Why:** an unwatched level absorbs whatever the watched level refuses.
**How to apply:** when planning features for a page, budget and report tabs, header actions and total affordances alongside the nav count, before the work lands.

Related: a private note
