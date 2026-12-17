---
name: a-saved-view-carried-only-filters-so-turning-list-pages-into-views-dropped-their-page-features
description: "In Oct 2026 an nc-vue saved view could carry only filters and a sort, so converting dossiq list pages (team queue, Aan mij toegewezen, AVG-verzoeken) into views on Zaken silently dropped counts, chips, side cards, columns, tabs and urgency order; inventory the page first and keep it a page until the view can carry everything."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

On 19-20 Oct 2026 a lane converted dossiq list pages into default views on the cases list, following the "a filtered list is a view, not a page" rule. As built it would have lost: the team queue's counts, case-type chips, Team vandaag side cards, waiting-time column and menu count; Aan mij toegewezen's urgency order, urgency cards, workload strip and "standing in for" group; AVG-verzoeken's tabs, notice and columns. Pins to the old pages would have led nowhere.
Cause: a saved view carried only filters and a sort. nc-vue then gained view settings (header, tabs, counts, chips, side cards, columns, cards, sort, components above/below, menu count, and fixed filters the reader cannot clear), released in library batch 18a (2.108).
Other traps met on the way:
- dossiq's profile settings REPLACED a view's settings wholesale; the merge rule was limited to views, because four simple-profile pages rely on a setting replacing its section.
- Keeping the old menu ids on the new views made existing pins keep working; a separate pin-migration step would have put the item in the menu twice.
- planninq, integriq and stackiq had no real list page to hang a view on; "Mijn taken", Inkomend/Uitgaand and "In gebruik" stayed pages.
**Why:** a conversion that "fits the rule" can still remove what users have.
**How to apply:** before turning a page into a view, write a restore list of everything the page shows and does; if the view cannot carry one item, the page stays a page until the library can. Keep old routes as redirects and old menu ids.

Related: [[a-route-removed-from-a-menu-must-stay-reachable-elsewhere]] [[no-case-type-specific-pages-users-make-views]] [[every-app-menu-ends-with-mijn-filters]]
