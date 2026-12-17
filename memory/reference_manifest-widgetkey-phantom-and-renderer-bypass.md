---
name: manifest-widgetkey-phantom-and-renderer-bypass
description: "A v2 manifest key can be SCHEMA-LEGAL but read by nothing — CnPageRenderer's body-widget branch bypasses CnDetailPage entirely, and unresolvable widgetKeys render silently. Six live-dead instances in hrmq; gate with check:widget-keys."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5aa98086-5c1a-4108-a68a-f4c080302f3c
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔥🔥 **The app manifest is a CONTRACT with `@conduction/nextcloud-vue`. The v2 JSON schema says a key is LEGAL; the RENDERER decides whether it is REAL.** Those drift, and every drift is invisible to `check:manifest` (Ajv-only) and to every unit test. Only a live browser finds it. Six instances in hrmq (2026-07-16), all shipped green:

**A. `CnPageRenderer` BYPASSES `CnDetailPage` entirely.** For a v2 manifest, if a page has ANY `widgets[]` entry with `slot:"body"` — which every page has after the `manifest-migrate` widget-dialect convergence — the renderer takes the `widgetsBySlot.has('body')` branch and renders `CnWidgetGrid` DIRECTLY. `CnDetailPage` is only a fallback and never mounts. **Anything only CnDetailPage reads is therefore dead**, including its documented `config.headerActions` AND `config.lifecycleActions`. In hrmq this killed 14 action buttons and **all 20 pages' approve/reject lifecycle buttons — the app's entire submit-approve-reject workflow had no clickable button.** Fix = a `widgets[]` entry with `slot:"header-actions"` + a registered widgetKey.

**B. Unresolvable `widgetKey` renders silently.** `CnWidgetGrid` resolves a key only via nc-vue's built-ins or the consumer registry (`src/registry.js`, the `effectiveRegistry`/`cnRegistry` override path it checks FIRST). Unresolvable → nothing / "Widget unavailable", schema still valid. Hits: `audit` ×43 (real key is **`audit-trail`**), `actions` ×14 (`CnActionButtons` was never in BUILT_IN_WIDGETS → register it yourself), `stat` ×31 (registered in nc-vue SOURCE but the bare side-effect import got TREE-SHAKEN out of the bundle).

**C. Prop-contract drift is the same class.** `integration` was NOT a phantom (`CnIntegrationWidget` is built in) — but hrmq passed `integrationId` where the component takes `only`, so it silently rendered all-integrations mode instead of the intended single tab. Schema-legal, wrong behaviour, no error.

**D. `CnLifecycleActions` needs a BRIDGE.** Unlike `CnActionButtons` (which injects `cnDetailObjectContext` itself and works from any slot), `CnLifecycleActions` takes plain props and injects nothing, while `CnWidgetGrid` supplies `objectData` not `object` — so a naive registration renders ZERO buttons. hrmq ships `src/widgets/LifecycleActionsWidget.vue` mapping `objectData`→`object` and backstopping the `@reload` event `CnWidgetGrid` never wires.

## The gate: `npm run check:widget-keys` (hrmq `tests/validate-widget-keys.js`)
🔴 **Both obvious gates are THEATRE — empirically disproven:** grepping the bundle for `registerDashboardWidget(` fails (minifiers rename the binding, so it's absent for every catalog widget regardless); grepping for the widgetKey literal is WORSE (`main.js` does `import bundledManifest from './manifest.json'`, so every key is embedded verbatim and always "passes").
✅ **The honest method:** generate a throwaway webpack entry reproducing the real reachability trigger (`CnDetailPage.vue`'s `import '../CnWidgetGrid/registerDashboardWidgets.js'`), build via the app's REAL webpack config with `USE_LOCAL_LIB=false` (test the installed package = CI/prod, not a dev sibling checkout) + `NODE_ENV=production` (real tree-shaking), **execute the bundle under Node (jsdom — the catalog imports leaflet/toast-ui at import time)** and read nc-vue's exported `getWidgetTypeEntry()`. Self-validate the harness: a probe without the trigger must yield a tiny bundle with the catalog absent. Proven to fail on a re-injected `audit`. Cannot check prop contracts (decorative undeclared props are legitimate) — documented, not faked.

Upstream: nc-vue **#228** (CnStatWidget tree-shaken + CnActionButtons unregistered + the headerActions bypass), **#231** (`useSelfFetchList` didn't resolve `@workspace` tokens — same family, index pages). Note: nc-vue's `sideEffects: ["**/Cn*Widget/index.js"]` now protects `CnStatWidget`, so that specific tree-shake no longer reproduces.

Same family as [[orphaned-capability-defect-class]] — implemented, spec `done`, tests green, NOTHING renders it. **Schema-valid ≠ rendered.** Related: [[never-line-grep-a-minified-bundle]], [[webpack-vue]].

- Scope correction (26 Sep 2026): the bypass fires only for PAGE-LEVEL `widgets[]`. In nc-vue v2.40.0, CnPageRenderer.vue:586-591 builds `widgetsBySlot` from `page.widgets` alone.
- A detail page that keeps its widgets under `config.widgets` (humaniq, hrmq#115) still mounts CnDetailPage, which renders `config.headerActions` and `config.lifecycleActions`.
- nc-vue v2.55.1 still documents the page-level case as a KNOWN GAP; it is filed as nextcloud-vue#1265.
- Before calling a page's actions dead, check where its widgets live: page-level means dead, `config.widgets` means they render. The humaniq `src/registry.js:33-58` note is stale (humaniq#492).
