---
name: the-page-actions-menu-always-carries-refresh
description: "CnActionsMenu renders Refresh unconditionally with showRefresh defaulting true, so any app-declared Refresh ships a duplicate; gate-104 now catches it."
metadata:
  node_type: memory
  type: reference
  originSessionId: 72b7dfd3-103d-4c12-a467-30c0343465d0
  modified: 2026-08-31T21:32:52.851Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**`CnActionsMenu` renders Refresh as the FIRST item of the page-level Actions menu, and `showRefresh` defaults to `true`. Any Refresh an app declares itself is therefore a SECOND one.**

Reported by a user on the dossiq dashboard: "Refresh" as a toolbar button and again as the first Actions-menu item. Five fleet surfaces had it on 2026-08-31: dossiq, hermiq and larpinq via a manifest `"type": "refresh"` headerAction; opencatalogi and shillinq via a hand-written button in the `#actions` / `#header-actions` slot. All fixed; **gate-104 `duplicate-page-refresh`** now enforces it.

🔑 **The manifest case is a pure duplicate.** `actionsDispatcher.js` dispatches `"type": "refresh"` as `emit(PAGE_REFRESH_CHANNEL, {})`, the exact signal the menu broadcasts on `refresh-channel="cn:page:refresh"`. Deleting the headerAction changes nothing else.

🔴 **The Vue case is WORSE than a duplicate, and deleting the button alone breaks it.** On both apps the hand-written button called a host method (`loadDashboardData`, `loadProgrammes`) that was **not subscribed to `cn:page:refresh`** — so the app's button worked and the menu's Refresh did **nothing**. Removing the button leaves only the dead one. Wire `@refresh` on the page host (and `:refreshing` for the spinner).

🔑 **Two supported shapes, never both:** drop the app's own Refresh, or keep the button and stand the menu item down with `showRefresh: false` (manifest `config` key, or the prop). openregister's dashboard does the latter.

⚠️ **In e2e, the item is `role=menuitem`, not `role=button`**, and the popover mounts OUTSIDE the page content, so a locator scoped to `main` finds nothing. Open with `getByRole('button', {name: /^Actions$/})` scoped to content, then `page.getByRole('menuitem', {name: /^Refresh$/})` unscoped. Per-widget menus render their own "Actions" buttons, so scope the opener.

Related: [[a-data-testid-lands-on-the-components-root-not-its-button]] · [[a-dashboard-widget-type-resolves-against-the-library-catalog]]
