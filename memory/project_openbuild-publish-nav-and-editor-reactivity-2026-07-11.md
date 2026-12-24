---
name: openbuild-publish-nav-and-editor-reactivity-2026-07-11
description: "OpenBuild publish/nav fixes + nc-vue in-app-editor reactivity fix (add-widget invisible) — code in repos UNCOMMITTED, live-deployed to :8080"
metadata:
  node_type: memory
  type: project
  originSessionId: 5f4c7350-103d-4b93-b75a-4aae945e7641
  hub: hub_programmes
  visibility: public
---

Session 2026-07-11: fixed the "publish doesn't work" cluster + legacy Actions menu + two nc-vue rendering bugs. All live-verified on :8080. **Code changes are UNCOMMITTED** in `apps-extra/openbuild` and `apps-extra/nextcloud-vue` (branch `feat/index-list-folder-onto-beta`) — need commits/PRs.

**openbuild changes (uncommitted):**
- `ApplicationDetailActions.vue` — removed legacy "Design pages"/"Design walkthrough" (superseded by in-app CnOpenBuildEditButton, ADR-041). Standalone designer routes/views KEPT (still used by Edit-{version} chevron, Pages/Menu widgets).
- `applicationContext.js` — `obLoadApp(force)` refetches; publish/unpublish now passes `force=true` (the `object` prop snapshot kept the toggle/badge stale → the whole "publish doesn't work" impression).
- `AppNavigationService.php` — 3 fixes: (1) boot-time OR query now `_rbac:false,_multitenancy:false` — on OCS/no-session requests the user is unresolved at boot and the RBAC-filtered query returned 0 published apps → NO nav entries ever registered (per-user gating still enforced in the closure); (2) closure hides via `type:'openbuild-hidden'` — **NC NavigationManager/AppMenu completely IGNORE an `enabled:false` key**, entries were leaking to non-owners; only a non-'link' `type` hides an entry; (3) order = `nav_order_base` app-config (default 100) + crc%100 instead of 1000+ (virtual apps sat dead-last in the menu — user read that as "icon not there"; it was at the bottom of the scrollable grid popover).
- `Application.php` boot() catch now actually logs (was silent).

**nc-vue changes (uncommitted, 3 components):** root cause of "Add widget doesn't appear": manifest is RAW (markRaw/shallowRef perf, audit item 9) until `useManifestEditor.enter()` calls `reactive()` in place; components/computeds that rendered PRE-enter never subscribed and **cannot wake up** — in-place `push()` keeps array identity so props never notify. Frozen-computed poison: a computed evaluated against raw data has zero deps → never dirty → cached forever. Fixes: (1) `CnDashboardPage`/`CnDetailPage` give `CnDashboardGrid` a `:key` on the edit flag → one remount per edit flip re-subscribes; (2) `hasWidgets`/`bodyGridLayout` read the (always-reactive) edit flag first → unfreeze on edit-enter (fixes empty-dashboard→first-widget); (3) `CnDashboardGrid` `.grid-stack-item-content` gets `border-radius: var(--border-radius-container-large, 16px)` instead of 0 — the opaque square backing poked out behind CnWidgetWrapper's rounded corners (dark-gray square in dark/tinted themes).

**Deploy topology CHANGED vs [[openbuild-deploy-path-and-cachebust]]:** openbuild on :8080 IS now bind-mounted (`openregister/custom_apps/openbuild` → container). PHP files: host `cp` works. `js/` is www-data-owned → host rsync FAILS; use tar → `docker cp` to /tmp → `docker exec` untar+chown.

**Build gotchas:** (1) openbuild webpack ignores local `../nextcloud-vue` when its stale `package.json` version (beta.141) doesn't satisfy `^beta.167` — the checkout is actually the beta tip; (2) building against local SRC fails: beta.169+ `useAppInstaller` imports `@nextcloud/password-confirmation` which webpack resolves against openbuild's **forced `@nextcloud/dialogs` alias to its own v3.2.0** (no `spawnDialog`); the published nc-vue dist BUNDLES password-confirmation+dialogs (#148) so consumers build fine; (3) consumers bundle `dist/nextcloud-vue.esm.js`, NOT `src/` — patching node_modules `src/*.vue` does nothing; rebuild nc-vue dist (`npm run build` = rollup) and swap the 3 dist files into consumer node_modules.

**node_modules patches on openbuild are EPHEMERAL** (dist swap + src edits) — wiped by next `npm install`. Durable path: land the 3-component nc-vue fix on beta → publish → bump openbuild dep → rebuild.

Issues filed: openbuild#134 (virtual-app support-dialog-seen 404 → dialog reopens every visit), openbuild#135 (Add-widget register picker misses the app's own per-version register).
Also: admin user theme set to `["dark"]` during repro (left enabled — matches user's own dark setup).
