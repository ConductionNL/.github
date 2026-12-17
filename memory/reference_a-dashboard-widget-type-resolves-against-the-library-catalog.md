---
name: a-dashboard-widget-type-resolves-against-the-library-catalog
description: "A manifest dashboard widget's TYPE resolves against the LIBRARY's widget catalog (registerDashboardWidget), not the app's `registry` prop and not the page's `slots` map — an unregistered type renders 'Widget not available' with nothing logged."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-08-31T19:31:52.037Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **A manifest dashboard widget is resolved by its `type` against the LIBRARY's own
widget catalog** — `registerDashboardWidget()` / `getWidgetTypeEntry()` in
`CnWidgetGrid/dashboardWidgetRegistry.js`. It is **not** resolved against:

- the app's `registry` prop (`kind: 'widget'` entries) — that is for PAGE components
  and slot overrides, and
- the page's `slots: { "widget-<id>": "ComponentName" }` map — that feeds
  `CnDashboardPage`'s `#widget-<id>` slot, which its branch chain only reaches via
  `hasWidgetSlot()`.

⚠️ **An unregistered type renders `Widget not available` and logs NOTHING.** That is
indistinguishable from a wiring mistake, so it invites exactly the wrong debugging.
`CnPageRenderer` *does* warn when a `slots` entry fails to resolve — the absence of that
warning means the slot resolved fine and the problem is elsewhere.

**The fix, in the app's `main.js`:**

```js
import { registerDashboardWidget } from '@conduction/nextcloud-vue'
registerDashboardWidget('project-panels', { renderer: DashboardPanels, defaultContent: {} })
```

with the manifest widget declaring `"type": "project-panels"`.

🔑 **Read `CnDashboardPage`'s branch order before theorising** — `missingRequiredApp` →
`isTile` → `hasWidgetSlot` → `isChart` → `isStatsBlock` → `isIntegration` →
`isNcWidget` → **`registryRenderer(item)`** → unknown. `registryRenderer` is the one that
consults the catalog, and it is LAST. Enumerating `<template v-if` alone misses it: the
final branches are on other tags.

## The sibling trap: `CnStatWidget`'s icon has its own catalog

`CnStatWidget` renders its `icon` through `CnWidgetIcon` → `widgetIcons.js`, a curated
**~57-name** map — not `@mdi`, and **not** the app's `registerIcons()` registry either.
`AccountGroupOutline` and `ArchiveOutline` exist in `vue-material-design-icons` AND were
registered via `registerIcons()`, and still silently rendered the default grid glyph,
because `getIconComponent()` falls back to `DEFAULT_ICON` for any unknown name.

🔑 The registry keys are things like `AccountGroup`, `History`, `FolderOutline`,
`Package`, `ClipboardList` — grep `widgetIcons.js` for the map before choosing a name.
The app's `registerIcons()` DOES drive `CnAppNav`, which is why nav icons can be right
while KPI icons are wrong in the same screen.

## Two measurement traps this cost me

⚠️ **`setCacheDisabled` alone was not enough.** Nextcloud's `?v=` asset cachebuster does
not change on rebuild, and two intermediate readings were stale bundles that made working
fixes look broken. Use `Network.clearBrowserCache` too, and settle it by fetching the
asset from inside the page and grepping it:
`await (await fetch(src, {cache:'reload'})).text()` then `.includes('<marker>')`.

⚠️ **The app dir name need not match the app id.** planninq is served from
`custom_apps/planninq`, bind-mounted from `apps-extra/planix`, and a second directory
`planninq-bump` also declares `<id>planninq</id>`. Confirm with
`occ app:getpath <id>` plus an **inode** comparison before believing you are editing the
served copy.

Found 2026-08-31 converting planninq to the manifest shell (planninq#530). See
[[i-measured-the-wrong-version-three-times]] and
[[verifying-css-with-important-hides-the-cascade-bug]].
