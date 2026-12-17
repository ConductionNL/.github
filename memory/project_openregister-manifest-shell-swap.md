---
name: openregister-manifest-shell-swap
description: "OpenRegister frontend migration onto the nc-vue manifest system (full CnAppRoot shell swap) — state, prior stale spec, and verified gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: d9cf1ace-0c9d-4b1f-b991-bd5c112fa3e0
  hub: hub_programmes
  visibility: public
---

2026-05-27: Investigated putting OpenRegister's OWN frontend onto the @conduction/nextcloud-vue manifest system (it's the backbone/producer but doesn't run its own UI on it). User decided: **full CnAppRoot shell swap**, **bundled static manifest** (fleet-consistent, NOT the runtime /api/manifest path), **new supersize change + archive the old stale one**.

**Manifest system recap:** CnAppRoot (full shell) wraps CnPageRenderer (router-view type-dispatcher) + CnAppNav (menu). Pages name components as STRINGS; the host supplies a string→component map. Repository-specific components = the `customComponents` registry (e.g. docudesk/src/registry.js, decidesk/src/customComponents.js) for `type:"custom"` pages. Fleet versions: docudesk beta.58, procest beta.40, decidesk beta.101, OR beta.103.

**OR's current state (mixed / partly diverged from the old spec):** manifest.json EXISTS with full 24-item menu[] but `pages: []` empty; MainMenu.vue already renders CnAppNav (Tier 3 done out-of-band); main.js does NOT call useAppManifest; App.vue hand-mounts NcContent+MainMenu+Views+SideBars+Modals+Dialogs+manual CnSupportDialog (its own comments say "not CnAppRoot yet"). 30 routes in router/index.js. OR's js/ is gitignored + bind-mounted (host build auto-deploys).

**Prior spec is STALE:** `openregister/openspec/changes/openregister-adopt-app-manifest` (4/4 artifacts, authored 2026-05-15, tasks ALL unchecked) scoped only Tier 1→2 and EXPLICITLY DEFERRED Tier 3 (CnAppNav) + Tier 4 (CnAppRoot) to named successors `openregister-adopt-app-manifest-tier-3/-tier-4` (never created). Reality moved past it (menu/CnAppNav built without following it). Being superseded by the new change.

**Tier-4 blocker (cited in old design) is now RESOLVED** — CnAppRoot exposes: loading phase (#loading + isLoading prop), capabilities/availability guard (requiresApps), #menu override, #sidebar (decidesk hosts CnObjectSidebar there), #footer (docudesk hosts Modals/Dialogs there), auto CnSupportDialog, dependency-missing phase. OR's App.vue pieces map cleanly (MainMenu→#menu, SideBars+CnObjectSidebar→#sidebar, Modals+Dialogs→#footer, initializeAppData stays in App.vue mounted, objectSidebarState provide unchanged).

**TWO VERIFIED GOTCHAS the spec MUST handle:**
1. **`:requires-apps="[]"` is MANDATORY.** CnAppRoot defaults requiresApps:['openregister'] → would render "OpenRegister missing" empty-state INSIDE OpenRegister. OR is the foundation, must opt out.
2. **v2 manifest + customComponents = deprecation warning** (CnAppRoot.vue ~L911-930): warns to use the v2 `registry` prop (kind:'page', ADR-036) instead. OR's manifest is v2. Fleet still uses customComponents despite v2 — decide in design: match fleet (customComponents, simplest) vs adopt ADR-036 registry. See [[long-term-app-feature-decisions]].

Backbone (ManifestController/ManifestService/Application entity) stays untouched — frontend-only. See [[opsx-strict-workflow]], [[use-hydra-skills-not-generic-agents]].

**APPLIED 2026-05-27 (opsx-apply, change done):** Implemented as ALL-31-pages `type:"custom"` (NOT the index/detail split the user picked) — discovered at apply time that OR's registers/schemas/sources/applications/endpoints/entities + objects/tables browsers are OR's own foundation entities (dedicated controllers/stores), NOT register-stored objects, so built-in CnIndexPage/CnDetailPage (resolve via useObjectStore by register+schema slug) cannot drive them. All-custom = pure shell swap, zero page-render behaviour change (design's documented D3 fallback). Files: src/manifest.json (31 custom pages, menu byte-preserved), src/customComponents.js (flat 30-component map), src/main.js (routesFromManifest + RoutePageRenderer={...CnPageRenderer} clone, kept registerIcons+integration bootstrap), src/App.vue (CnAppRoot + `:requires-apps="[]"` + #menu=MainMenu/#sidebar=SideBars+CnObjectSidebar/#footer=Modals+Dialogs, dropped manual CnSupportDialog), src/router/index.js DELETED, tests/validate-manifest.js (now resolves v2 schema when manifest declares it; vendored tests/schemas/app-manifest-v2.schema.json since published beta.103 ships only v1 — also fixed a PRE-EXISTING red: nav+footer rejected by v1).

**v2 custom pages REQUIRE a `_note`** field (per app-manifest-v2 schema's if/then) documenting why a built-in wasn't used — added to every page.

**Build/test gotchas confirmed:** OR needed a clean `npm install` (no --legacy-peer-deps) to build (node-polyfill-webpack-plugin etc. were skipped); production webpack build ~5.5min/16GB RAM. js/ www-data-owned → `docker exec -u root nextcloud chown -R 1000:1000 .../js` before emit. Results: jest 195/195 pass; check:specs+check:manifest pass; eslint/stylelint clean on changed files. e2e (`npm run test:e2e`) FULL suite times out (leaf-screenshots too slow); subset (api-smoke+integration specs) = 30 pass / 6 fail, ALL 6 pre-existing/env (notification 404 + object-envelope backend; tasks/openproject/calendar provider 5xx = apps not installed; integration-mount uses a `#/objects/...` HASH url but OR router is history-mode → lands on dashboard). Integration-registry capability suite GREEN (task 8.1 ok). Manual browser-1: dashboard + /registers render via CnPageRenderer, support dialog once, NO missing-app empty state.

**Non-fatal lib-layer console error to chase in nc-vue (NOT per-app):** `TypeError: Cannot destructure property 'formBoxItemClass' of 'useNcFormBox(...)' as undefined` — NcButton's useNcFormBox returns undefined, likely surfaced by CnAppRoot auto-mounting CnAiCompanion; a @nextcloud/vue / @conduction/nextcloud-vue interaction (dual-instance/inject), see [[vue-logic-in-ncvue]]. Shell + all surfaces still render. e2e run regenerates docs/static/screenshots/*.png + leaf-verification.json — revert those before commit.

**FIXED + MERGED 2026-05-27 (ConductionNL/openregister#1958, closed):** Root-caused by source-mapping the failing frame to `@nextcloud/vue NcButton-…cjs:171` bundled inside `openregister-integration-global.js`, rendered by `main.js`'s Vue tree. Confirmed it ships (reproduced under `OR_SKIP_LOCAL_NCVUE=1` prod-config build, not a `useLocalLib` dev artifact). Root cause = **ADR-019 dual-Vue trap**: OR loads `main` + `integration-global` as separate entry bundles on the same page, each bundling its own `vue`+`@nextcloud/vue`. The registry singleton on `window` holds component OBJECTS registered by integration-global (first-wins via `addInitScript` loading earlier); when main renders them, NcButton's composition-API `inject(NcFormBoxKey, ...)` runs against integration-global's vue (no active instance on main's tree) → `undefined` → destructure throws.

**Fix (ConductionNL/nextcloud-vue#456 → beta, backward-compatible):**
- New `src/integrations/libComponents.js` exports `LIB_INTEGRATION_COMPONENTS` (id → component-refs map from `builtinIntegrations`), resolved per-bundle.
- `registerBuiltinIntegrations`/`registerLeafIntegrations` mark every lib-owned registration with `__libOwned: true`; `registry.js` preserves the marker on the normalised entry.
- `useIntegrationRegistry` (per-bundle composable) adds `resolveTab(id)` + updates `resolveWidget(id, surface)` to swap to LOCAL components for lib-owned ids (with AD-19 surface fallback). Consumer-custom registrations (no marker) keep using the shared registry's stored component — same-bundle, no mismatch.
- `CnObjectSidebar.resolveRegistryTab` uses the composable's resolveTab instead of `provider.tab`. `CnDetailGrid`/`CnIntegrationWidgetGrid` already went through `resolveWidget` → transparently fixed.
- No public API changes (`register()` still requires `tab`+`widget`; `resolveTab` is additive). All 5 integration test suites (CnDetailGrid/CnDetailPage/CnDashboardPage/CnObjectSidebar/CnFormDialog) pass. 5 other suites (CnTalkTab/CnDataMatrix/CnSearchPage/validateManifest.{detailSidebarTabs,wikiStabilise}) fail identically against HEAD without the fix = pre-existing.
- Browser-verified: `useNcFormBox(...)` undefined error gone; only the 3 pre-existing NC `user_status` 500s remain.

OR PR #1961 (the manifest shell swap) merged to development simultaneously. Both feature branches were ~1 commit ahead of their respective target branches (OR: development; nc-vue: beta) — clean PRs.
