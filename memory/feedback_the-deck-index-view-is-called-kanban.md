---
name: the-deck-index-view-is-called-kanban
description: "Superseded the same day: the columns-per-status index view stays 'board' (not kanban, not deck). Ruben first asked to rename it to kanban, then decided 'board' is better (19 Oct 2026)"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  visibility: public
---

The four index views in nextcloud-vue are **table, cards, board, map**. "Board" is cards in columns per status. Ruben sometimes calls it "deck"; there is no `deck` view mode in code, and every `deck` in code is the Nextcloud Deck app.

**Why:** 19 Oct 2026, Ruben asked to call the "deck" view "kanban". The rename lane found that the view is called `board`. Asked to confirm, Ruben said "boards is better than kanban, let's leave it at that". The rename branches (nc-vue and dossiq `feat/kanban-view-mode`) are abandoned and must not be merged.

**How to apply:** keep `board`. When Ruben names a view by a word that does not exist in the code, check which mode he means before renaming anything. Related: [[index-sorting-and-saved-filters-live-in-the-sidebar]].
