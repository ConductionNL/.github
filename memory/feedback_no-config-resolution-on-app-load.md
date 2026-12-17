---
name: no-config-resolution-on-app-load
description: No app may resolve or check its configuration on app/page load — that belongs in install and update commands
metadata:
  node_type: memory
  type: feedback
  originSessionId: 60020fbd-1857-414e-a0ef-142f80c269a8
  modified: 2026-08-14T20:11:20.045Z
  hub: working-style
  visibility: public
---

**No app should check its configuration on app load. That is done on install and update commands.** (Ruben, 2026-08-14.)

Resolving configuration at request time means every page load pays for work whose answer
only changes at install/update. The canonical violation found on 2026-08-14: opencatalogi's
`objectStore.fetchCollection()` guarded with `if (!this.settings) await this.fetchSettings()`,
and `fetchSettings()` pulled `/api/settings` — **11.5 MB, 348 registers × 2,814 full schemas** —
purely to build the objectType → register/schema map in `_registerTypesFromSettings()`.
That map is configuration. It changes on install and update, not per page view.

**Why:** configuration resolution is a build-time answer being recomputed at runtime, on every
request, for every user. It also silently couples an unrelated feature (rendering one small
dashboard widget) to the size of the whole instance's register set — so the cost grows with
data volume that the feature never reads.

**How to apply:**
- Compute the mapping in a repair step / `occ` command that runs on **install and update**, store the
  result in app config, and serve it to the frontend as slim initial state (`IInitialState`).
- A page-load code path may READ resolved config; it may not RESOLVE it.
- When a widget or view needs config, the question to ask is "what changed since install?" — if the
  answer is "nothing", it must not be a request.
- Applies to the whole fleet, not just opencatalogi. See [[dashboard-widget-script-loading]].

Related: [[always-fix-preexisting]] · [[architectural-decisions-belong-in-adrs]]

**Earlier instance (2026-01-20, harvested from prompts-2026-01.md):** on the hosted softwarecatalogus acceptance env the logs filled with opencatalogi `SettingsService` errors because opencatalogi and softwarecatalog tried to import their configuration on every Nextcloud request. Ruben: "we should only do that on app update or install, or else we have unnecessary performance drain". So the rule predates 2026-08-14 by seven months.
