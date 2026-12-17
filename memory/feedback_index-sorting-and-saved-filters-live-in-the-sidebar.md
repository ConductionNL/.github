---
name: index-sorting-and-saved-filters-live-in-the-sidebar
description: "Ruben 19 Oct 2026: on index pages, sorting is done in the table's column headers (table view) or in the sidebar (list, card, map views), never in a toolbar sort select; saved filters and all their options (save, edit, share, delete, copy, defaults, add to the left app menu) live in the filters sidebar"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  visibility: public
---

Ruben, 19 Oct 2026, reviewing dossiq "Aan mij toegewezen" on :8080, where a toolbar sort select ("Urgentie") had been added:
> "the ordering of tables should be present in the table headers (if the table view is on); for list, deck and map view the ordering can be done through the sidebar. The saved filters and their options (sharing, adjusting, deleting etc) should also be maintained through the filters sidebar. Including the option to add them to the main app menu (in the left)."

**Why:** one place per concern. Sorting sits where the data is shown, or in the panel that already holds Zoeken and Kolommen. A toolbar select duplicates it and clutters the toolbar.

**How to apply:**
- Never add a toolbar sort select.
- Table view: sortable column headers. Keep them, even when a board draws a list without headers; that is the list view.
- List, card and map views: a "Sorteren" section in the index side panel.
- Saved filters: the filters sidebar holds list, apply, save, edit, share (users and groups, by Nextcloud's sharing rules), delete, copy, read-only defaults, and "add to the main menu" on the left.
- The toolbar keeps only the "Filter opslaan" entry point.

Related: [[pages-are-manifest-config-over-abstract-widgets]], [[no-user-settings-pages]], [[the-drawn-boards-are-the-ui-canon]].
