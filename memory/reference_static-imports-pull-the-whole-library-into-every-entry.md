---
name: static-imports-pull-the-whole-library-into-every-entry
description: launchpad's 22 MB entry and 13-17 GB build came from static import chains (widget registry, shell dialogs, a dynamic import('@mdi/js') pinning all icons); fixed with lazyComponent() in nc-vue 2257 and launchpad 1583
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---
**Trap.** Tree shaking cannot help when every component is reached by a real static import. In nc-vue the culprits were `registerDashboardWidgets.js` + every `Cn*Widget/index.js` (renderer and form of ~100 widgets), `BUILT_IN_WIDGETS`, the integration descriptors, and the shell (`CnAppRoot`, `CnPageRenderer`, `CnBuildiqEditButton`, `CnActionButtons`) importing every `v-if` dialog. `pageTypes.js` was already async; the 23 Nov diagnosis chains in the ledger were partly wrong because stats `reasons` include modules that are not in the chunk. Filter parents to the chunk (tools in `~/sig-lanes/bundle-split/tools/{why,dom}.py`; dom.py prints dominator-tree retained sizes = what an async boundary would move out).

**Fix (nc-vue #2257).** `lazyComponent(loader, name)` keeps the loaded definition in a shallowRef, so `declaredPropNames()` recomputes; the wrapper is named `Lazy<name>`, forwards attrs/slots and exposes the inner instance to refs. A registry that holds component references must use it, not `defineAsyncComponent` (whose `__asyncResolved` is not reactive, so `pickDeclaredProps` would pass every content key to the DOM). Dropped `**/*.vue.js` from `sideEffects`, or a re-export in a side-effectful `index.js` drags the component back in.

**Second trap: one dynamic `import('@mdi/js')` anywhere keeps all 7,000 icons** in whatever chunk the static `import { mdiX }` calls put the module (webpack has one copy, usage is global). launchpad routes dynamic requests to `@mdi/js/mdi.js?on-demand` with a NormalModuleReplacementPlugin: main 10.7 -> 4.8 MB.

**Third: `@nextcloud/vue` 9 has no `sideEffects` field**, so its whole barrel (emoji data, rich text, date picker) ships; a module rule `sideEffects: false` on its dist fixes it per app.

**Measure** with a main-only production-mode build, `minimize: false`, then terser on the output: dev mode keeps HMR and devtools code, and unminified prod keeps unused declarations. Remaining after these: library CSS (2.1 MB, imported as JS in every entry) and translation catalogues.

Related: [[ncvue-dashboard-widget-tree-shake-and-chunk-css]], [[ncvue-icon-browser-url-icon-injection]].
