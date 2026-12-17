---
name: dashboard-widget-script-loading
description: "NC's getWidgets() calls load() on EVERY widget of every enabled app — 147 MB of JS on pages with no dashboard"
metadata:
  node_type: memory
  type: reference
  originSessionId: 60020fbd-1857-414e-a0ef-142f80c269a8
  modified: 2026-08-14T20:11:36.918Z
  hub: working-style
  visibility: public
---

**`IDashboardManager::getWidgets()` is not a getter — it has a side effect.**
`OC\Dashboard\Manager::getWidgets()` calls `loadLazyPanels()`, which calls `$widget->load()` on
**every registered widget of every app enabled for the user**. The only filters are "app enabled
for user" and `IConditionalWidget && !isEnabled()`. **It never consults the user's dashboard layout.**
`load()` is where widgets call `Util::addScript()`, so merely *enumerating* widgets injects
every widget's JS.

Measured 2026-08-14 on the dev instance:

- `/apps/dashboard/` — **147.58 MB** of uncompressed JS, 71 files. Layout held 6 widgets; **20** widget
  bundles loaded.
- `/apps/launchpad/` — **147.48 MB**, ~the same set, on a page with **no dashboard at all**.
- **28 identical `TypeError: Cannot read properties of undefined (reading 'register')`** on launchpad:
  every bundle calls `OCA.Dashboard.register(...)`, but `OCA.Dashboard` only exists on the dashboard
  page. Hits core apps too — photos, circles, tasks, polls, cospend, bookmarks, recommendations.

launchpad **amplifies this deliberately**: `PageController::loadWidgetScripts()` loops
`$widget->load()` over all widgets "so legacy widgets can register via OCA.Dashboard.register" —
while never defining `OCA.Dashboard`. So it pulls 147 MB to power a feature that then throws.

⚠️ **Second multiplier — widget bundles duplicate each app's own code.** The fleet's
`webpack.config.js` sets `default: false` / `defaultVendors: false` with cacheGroups only for
`@nextcloud/vue` and a narrow vendor list. There is **no cacheGroup for the app's own `src/`**, so every
widget entry re-bundles the object store and friends. The tell is near-identical sizes: opencatalogi's
5 widget bundles are 1,628–1,738 KB each. Same copy-pasted pattern in procest, pipelinq,
softwarecatalog, docudesk.

🔑 Per-app JS on one page: openregister 21.8 MB, procest 20.9, opencatalogi 19.3, pipelinq 17.4,
softwarecatalog 14.5, docudesk 12.9, petstore 12.0, hermiq 10.5.

⚠️ Measuring gotcha: on a warm cache `transferSize` is **0** — use `decodedBodySize`. And a resource's
`duration` includes queueing, so a request can read as 12,981 ms during page load while an isolated
fetch of the same endpoint is 1,092 ms. Measure in isolation before blaming the server.

Related: [[no-config-resolution-on-app-load]] · [[api-green-is-not-ui-green]]
