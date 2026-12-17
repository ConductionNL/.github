---
name: layout-editing-lives-under-buildiq
description: "Ruben 18 Oct 2026: 'Indeling aanpassen' (in-page edit-layout button on dashboards and userLayout pages) must go everywhere; arranging a page is buildiq functionality, reached through the buildiq button in the app header"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-18T13:00:39.742Z
  visibility: public
---

Ruben, 18 Oct 2026, answering whether dossiq's in-page "Indeling aanpassen" (Edit layout) button should stay, given that the boards don't draw it:

> "indeling aanpassen needs to go everywhere, that's a buildiq functionality under the buildiq button"

**Why:**
- The boards draw no in-page edit button.
- Arranging tiles and widgets is page building, and that is what buildiq (the orange button in the app header) is for.
- Apps should not each carry their own layout editor.

**How to apply:**
- No app page in the fleet shows an in-page "Indeling aanpassen" or Edit layout button: set `allowEdit: false`, or the equivalent, on dashboards and userLayout pages.
- Copy must not tell users to use "Indeling aanpassen". Point at buildiq instead.
- If layout editing isn't reachable through the buildiq button for a page, that's a buildiq gap to build, not a reason to keep the in-page button.

Related: [[pages-are-manifest-config-over-abstract-widgets]], [[the-drawn-boards-are-the-ui-canon]], [[no-user-settings-pages]].

- Consequence found 18 Oct 2026 (dossiq builder H): on pages with `config.userLayout: true` only the in-page button could SAVE the per-user arrangement, so once it was removed a buildiq drag was lost on reload. Ruling: dossiq's dashboards dropped userLayout, so everyone sees the layout set in buildiq (feat/screens-r14-no-inpage-layout-edit, f524fe02f; any saved personal arrangement is discarded), and nextcloud-vue item 46 makes CnDashboardPage write buildiq geometry to the manifest delta on userLayout pages for other apps. This supersedes the older rule in [[nc-vue-page-views-and-per-view-layouts]] that every userLayout page needs `allowEdit` (dossiq #3330 test).

**Trap (18 Oct 2026, BLD-Dq-H, read from nextcloud-vue 2.100 source):** removing the in-page Edit button is not enough on a page with `userLayout: true`. CnDashboardPage's `onLayoutChange` sends every drag into the reader's personal arrangement (`userLayoutItems`) and returns early; that arrangement is saved only by the in-page `toggleEdit()`, so a drag made through the buildiq button reaches neither the manifest delta nor the user store and is lost on reload. Ruling applied: drop `userLayout` from all six dossiq pages (Dashboard, MyWorkHome, Doorlooptijd, ProcessMiningDashboard, TermijnDashboard) so the page is the admin's layout for everyone; readers' previously saved arrangements are no longer read. `layoutIsBuildiqs.spec.js` runs the real `onLayoutChange` on a page without userLayout. Alternative not taken: fix CnDashboardPage to write geometry to the buildiq delta when buildiq is the editor.
