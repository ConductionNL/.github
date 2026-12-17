---
name: every-app-menu-ends-with-mijn-filters
description: "Ruben 19 Oct 2026 design rule: every Conduction app's left menu ends with a 'Mijn filters' section (pinned saved filters) at the bottom above the footer; app-specific sections like dossiq's 'Mijn zaaktypen' go; a list that is one list filtered (e.g. Woo-verzoeken) is a saved/default filter on the main list, never its own page"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  visibility: public
---

Ruben, 19 Oct 2026, looking at dossiq's left menu on :8080 ("Mijn zaaktypen > Woo-verzoek"):
> "woo verzoeken should not have a special page, it should be a filter in the cases page. Lets replace 'Mijn zaaktypen' with my filters at the bottom of the menu. This should be a design rule so all our apps should have a my filters page."

**Why:**
- One list concept with filters is cheaper and more consistent than a page per filtered list.
- Users pin what they need themselves.

**How to apply:**
- The left menu ends with "Mijn filters": the user's pinned saved filters, a standard part of nextcloud-vue's app nav, so every app gets it.
- Never add a dedicated page for "the main list, filtered". Ship it as a default saved filter (manifest `defaultSavedFilters`) that users can pin.
- Boards draw the section the same way. Saved filters themselves follow [[index-sorting-and-saved-filters-live-in-the-sidebar]].
- Ruben is weighing a rename of "filters" to "views" (19 Oct). Check whether it happened before naming new code.

Related: [[pages-are-manifest-config-over-abstract-widgets]], [[styling-fixes-must-also-work-in-regular-nextcloud-theming]].

**Update 19 Oct 2026 (Ruben):** saved filters are renamed to **views**: code `CnSavedViewsPanel`, `defaultSavedViews`, `cn_saved_view_menu`, `?savedView=`; Dutch UI word **"weergave"**. So the menu section reads **"Mijn weergaven"** (EN "My views") and the button "Weergave opslaan". This supersedes the earlier "Filter opslaan" / "Mijn filters" wording. "Filter" stays for column, facet and quick filters.
