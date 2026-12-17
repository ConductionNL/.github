---
name: launchpad-thin-offload-2026-06-21
description: "launchpad src/ thinning — offload generic dashboard/widget infra to nc-vue so any app can embed dashboards; Phase 1+2 done, Phase 3+4 remain"
metadata:
  node_type: memory
  type: project
  originSessionId: f3a1fe63-be5a-4305-b0f1-e8e204a3bca0
  hub: hub_programmes
  visibility: public
---

Goal (Ruben): launchpad src/ should be "nearly nothing (a store + sidebar)"; all generic dashboard/widget infra → nc-vue so other apps (openregister/opencatalogi/procest/pipelinq) can embed dashboards + place all widgets. Approved "Full program".

## Branches (topic, off development)
- nc-vue: **feat/dashboard-embeddable** (pushed). Off origin/development 0d426af4.
- launchpad: **feat/launchpad-thin-offload** (pushed). Off origin/development 5440b55a.
- (separate) nc-vue **feat/object-data-readonly-when** → PR #30 (a finished foreign WIP found uncommitted in the tree, recovered + committed standalone; user said "finish it").

## DONE + verified
- **Phase 1** (launchpad b789369c): deleted 6 dead modules + tests (useUrlSanitiser, useOrFeatureDetect, useDashboardLock + its api.js lock methods, utils/widgetForm, constants/gridConfig, Dashboard/DashboardMetadataPanel). 469 vitest.
- **Phase 2a** (nc-vue 6ee60b9f, ADDITIVE/backwards-compat): new util `placeNewWidget` + `getDashboardColumnOpts` (src/utils/dashboardPlacement.js, barrel+docs+spec); CnDashboardGrid gained `columnOpts`/`cellHeightCssVar`/`itemKey` props; CnWidgetWrapper honours `styleConfig.headerStyle.{backgroundColor,textColor}`. check:docs+jsdoc+build green.
- **Phase 2b** (launchpad c99cae37): Views.vue renders nc-vue **CnDashboardGrid** instead of local DashboardGrid (deleted DashboardGrid.vue+spec + stale src/__tests__/WidgetContextMenu.test.js). Map placements→layout, editMode→editable, gridColumns→columns, update:placements→layout-change; tile/widget dispatch moved to #widget slot; @contextmenu→useGridManager; :deep restores frosted-glass surface. Store still owns placement (placeNewWidget). **LIVE-VERIFIED :8080: cn-dashboard-grid renders, 15 items (7 widgets+8 tiles), blur preserved, 0 console errors, edit mode = resize handles + 15 edit cogs.**

## KEY DISCOVERY — nc-vue barrel is RICHER than the audit assumed
Already exported (in beta.121): CnAddWidgetModal, CnWidgetStyleEditorModal, CnWidgetVisibilityRulesModal, CnTextTableEditor, CnMenuItemEditor, CnNcWidgetGridPicker, CnWidgetGrid + full widget family. So most of "Phase 3 promote" is actually **repoint launchpad to existing exports + per-component compat-verify** (NOT build-new). BUT compat matters: the deep compat agent found WidgetRenderer (broad dispatcher: registry+legacy bridge+tile-store+provide() adapters) and AddWidgetModal (registry/sub-form coupled) should likely STAY-LOCAL; only DashboardGrid was a clean EXTEND-THEN-SWITCH.

## UPDATE — Phase 3 promotions DONE + merged to beta
- **CnWidgetEditCog** promoted to nc-vue; launchpad WidgetWrapper+TileWidget repoint, local deleted. Live-verified (15 cn-widget-edit-cog in edit mode).
- **Icon system** promoted: CnIconPicker (uploadFn-injected) + CnDashboardIcon + DASHBOARD_ICONS/DEFAULT_ICON/getIconComponent/isCustomIconUrl. launchpad repointed (AdminSettings/TemplatesPage/Sidebar→CnDashboardIcon, DashboardConfigModal→CnIconPicker via `iconUploadFn` computed since module imports aren't visible in template scope); deleted local IconPicker/IconRenderer/dashboardIcons (~460 lines). Live-verified (43 icons, 0 errors).
- **WidgetWrapper** header-style slimmed to CnWidgetWrapper.styleConfig.headerStyle; 3 orphaned utils deleted (textTable/videoUrlParser/menuActive).
- **nc-vue MERGED TO BETA** (origin/beta = e71a34b5: Phase2a + readonly-when + CnWidgetEditCog + CnIconPicker) → semantic-release publishes (npm 24h cooldown).
- **launchpad PR #108** (feat/launchpad-thin-offload → development, b914b1e3) — merges once the beta publishes (dep ^beta.101 auto-admits; CI red until then by design).

## UPDATE 2 — dead-code sweep + WidgetStyleEditor DONE (on beta + PR #108)
- **Dead-code sweep** (commits 1fd075c5 + 76aa44cd, ~3340 lines): deleted 4 orphaned feature views (Kiosk/PublicShare/TemplateGallery — never wired: launchpad has no vue-router, mounts WorkspaceApp not CnAppRoot, kiosk render returns JSON) + their stores/kioskRotationEngine/kiosk.css; 12 unreferenced backend classes (abandoned Db generic-entity layer + DashboardRequestValidator + ForbiddenExtensionException); 3 dead frontend files (TemplateCard, PublicSharePasswordDialog, KioskPlaylistModal); 21 orphaned api.js methods + 6 dead backend service methods. KEPT (intentional): TileService create/update/delete (@deprecated migration tooling), kiosk/public-share/template BACKEND routes.
- **WidgetStyleEditor → CnWidgetStyleEditorModal** (nc-vue ca8ba000 + launchpad 6b73bfcd): added `extraIconOptions` prop + `<img>`/URL branch to the lib modal (so nldesign icon pack stays app-side); launchpad passes a deep CLONE as `:widget` (modal mutates in place) + onStyleSaved() adapter bridges the mutate-in-place `@save(widget)` back to the immutable `updateWidgetPlacement(id, patch)` store path. Live-verified (modal opens, 34 nldesign icons, 0 errors).
- nc-vue **beta = ca8ba000** (all lib changes incl modal extraIconOptions). launchpad **PR #108 = 6b73bfcd** (grid+editcog+icons+styleeditor+dead-code; merges when beta publishes).
- The ONLY remaining "so many views" answer: WorkspaceApp + Views are the live workspace; the other 4 were orphaned → deleted.

## UPDATE 3 (2026-06-22) — env restore + NC-widget mount fix
- **Env after docker reset**: bind mounts went EMPTY in-container (WSL2 propagation glitch) — fix = `cd openregister && docker compose up -d --force-recreate --no-deps nextcloud` (keeps DB volume). Then 18 fleet apps enabled (occ app:enable nldesign was off). admin/admin login broke (restored DB had diff pw) → reset via `app:disable password_policy` → `OC_PASS=admin occ user:resetpassword admin --password-from-env` → re-enable policy + brute-force. (password_policy blocks "admin"; reset needs it off.)
- **nldesign icon path fix** (launchpad 5f9cc545): WidgetStyleEditor nlDesignIconOptions used hardcoded `/apps/nldesign/` (404; nldesign is in custom_apps → `/custom_apps/nldesign/`). Fixed via `imagePath('nldesign', 'icons/<name>.svg')`. + eslint --fix DashboardConfigModal (91→0, formatting-only).
- **NC dashboard widgets showed raw ids + "No items available"** (launchpad 38042844): ROOT CAUSE = CnNcWidgetWidget (nc-vue) reads OCA.Dashboard.callbacks[id]/widgets[id]/getWidget(id) for the native render-callback + title, but launchpad widgetBridge only stored callbacks in a PRIVATE Map. On the custom workspace page (no native NC dashboard registry) → every callback widget fell back. NOT a regression (WidgetRenderer/CnNcWidgetWidget/PageController byte-unchanged; pre-existing gap surfaced when viewing the full dashboard). FIX (launchpad widgetBridge.js): interceptRegistration mirrors callbacks → OCA.Dashboard.callbacks[id] + widgets[id].callback + defines getWidget (guarded, won't clobber native); new setWidgetMetadata(widgets) merges title/icon from availableWidgets, called by widgets store after loadAvailableWidgets. Live-verified: real titles ("Deals overview"/"My Leads"/"Recent activity" w/ items), no raw ids. Empty content for pipelinq/opencatalogi = no data in env (activity widget DOES render → mount works).
- **EVERYTHING ON DEVELOPMENT**: nc-vue development=ca8ba000 (=beta), launchpad development=38042844. GOTCHA: live-verify NC widgets needs the apps' dashboard scripts loaded on the page (PageController.loadWidgetScripts adds them — confirmed pipelinq/opencatalogi/docudesk scripts present).

## DEFERRED / KEEP-LOCAL (compat-verified)
- WidgetStyleEditor→CnWidgetStyleEditorModal: EXTEND-THEN-REPOINT — nc-vue `@save(widget)` mutate-in-place vs launchpad `@update(id,patch)` immutable store path; needs lib `extraIconOptions` (nldesign URLs) + an app-side save→patch adapter. NOT done.
- KEEP-LOCAL: WidgetRenderer (broad dispatcher), AddWidgetModal + WidgetPickerModal (registry/NC-catalog flows; CnNcWidgetGridPicker is single-select, wrong shell), ContainerWidget/Child nested grid + useNestedGridManager, widgetDataAdapters/graphqlClient/spendAnalytics/widgetBridge (app data plumbing), resourceService (mydash upload route).
- DashboardConfigModal has ~91 PRE-EXISTING vue/html-indent eslint errors (shipped that way, non-gating) — separate cleanup.
- GOTCHA: don't `git add` nonexistent `_generated/*` paths (aborts the whole add → empty commit). Don't perl/sed .vue files (no-scripting rule + caused duplicate-import errors). package.json keeps getting reformatted (tabs→spaces, beta.123) by env/npm — `git checkout origin/development -- package.json` before committing nc-vue.

## (historical) original REMAINING list — now mostly done
- WidgetWrapper headerStyle slim: drop the --lp-header CSS-var dance now that CnWidgetWrapper supports styleConfig.headerStyle.
- Per-component compat-verify + repoint where safe: WidgetStyleEditor→CnWidgetStyleEditorModal, textTable util→CnTextTableEditor, menuActive, etc. KEEP-LOCAL: WidgetRenderer, AddWidgetModal, ContainerWidget/Child (GridStack nesting+depth guard), useNestedGridManager, LinkButtonHost, widgetDataAdapters (app-side data glue).
- Promote genuinely-missing: WidgetEditCog→CnWidgetEditCog, Dashboard/IconPicker+IconRenderer+constants/dashboardIcons→Cn*.
- Phase 3d: graphqlClient + spendAnalytics + widgetBridge → nc-vue (generic, no mydash endpoints); repoint widgetDataAdapters.
- Phase 4: publish nc-vue beta (FF beta→ push triggers semantic-release; Codeberg runner slow ~30-40min, runs queue status=waiting), then launchpad CI greens (dep ^beta.101 auto-admits). Merge both topic branches to development.

GOTCHA: launchpad builds against UNPUBLISHED nc-vue Phase 2a → verify locally by building nc-vue + `cp dist/*.js ../launchpad/node_modules/@conduction/nextcloud-vue/dist/`; launchpad CI red until Phase-4 beta publishes (by design). Live-verify needs CDP newCDPSession→Network.clearBrowserCache+setCacheDisabled (fixed-name chunks cache hard; SW+caches clear alone insufficient).
