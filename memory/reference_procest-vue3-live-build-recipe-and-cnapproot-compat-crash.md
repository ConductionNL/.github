---
name: procest-vue3-live-build-recipe-and-cnapproot-compat-crash
description: How to build a real app (procest) on the Vue-3 lib + the CnAppRoot @vue/compat renderSlot crash the live 8080 test caught
metadata:
  node_type: memory
  type: reference
  originSessionId: 6f0e84a1-f836-4222-bfb5-6bf24a251a75
  modified: 2026-07-19T08:01:55.070Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

Live-verified 2026-07-18 (goal: procest on Vue 3 on 8080). Two durable results.

## 1. Per-app v9 churn recipe (procest, committed to feat/vue-3 dacf547e7 on Codeberg)

procest's OWN code needed almost nothing — the cost is **toolchain + transitive-dep alignment**. Build a worktree, `cp -a` the app's node_modules in, then:
- webpack `resolve.alias`: `vue$` → `@vue/compat` (a MODULE request, NOT a fs path — @vue/compat's exports map blocks dir-alias); `@nextcloud/vue$` → `node_modules/@nextcloud/vue/dist/index.mjs` (v9 is ESM-only: `exports['.'] = { import: './dist/index.mjs' }`, NO main/module, so a dir alias yields "Can't resolve").
- vue-loader 15→**17**, add `options.compilerOptions.compatConfig = { MODE: 2, COMPILER_FILTERS: true }`; add `@vue/compiler-sfc@3.5`; drop `vue-template-compiler`.
- package.json: `vue ^3.5`, add `@vue/compat ^3.5`, `@nextcloud/vue ^9`; `npm i --legacy-peer-deps` (other deps still peer-want Vue 2).
- **`npx vue-demi-fix`** — pinia 2.3 AND @vueuse still `import { set, del } from 'vue-demi'`; under Vue 3 the resolved vue-demi re-exports raw Vue 3 (no set/del) → `export 'set' was not found in 'vue-demi'`. vue-demi-fix repoints it at the v3 shim that defines set/del.
- Source (v9): `@nextcloud/vue/dist/Components/X.js` → `@nextcloud/vue/components/X` (v9 wildcard `./components/*` → `dist/components/*/index.mjs`, no `.js`); `import { t }` → `import { translate as t }` from `@nextcloud/l10n` (v9 dropped the `t` alias, keeps `translate`).
- Build `LOCAL_LIB_PATH=<lib-vue3-worktree>/src` (procest webpack aliases `@conduction/nextcloud-vue`→that). Error count fell 1153→368→20→10→0.

Deploy to 8080 SAFELY without host write-through: procest is bind-mounted (`apps-extra/procest`), its `js/` is **gitignored** (back it up, not git-restorable). Build in a worktree, back up `js/`→`js.prod.bak`, mv-swap the new `js/*` in. Restore = `rm -rf js && cp -a js.prod.bak js`. Backend PHP untouched; entry + shared-chunk filenames matched the old bundle so PHP `addScript` still resolves (only lazy async chunk names differ, referenced by webpack's own runtime).

## 2. 🔥 CnAppRoot crashes at render under @vue/compat — the real Vue-3 blocker

procest's Vue-3 bundle BOOTS on 8080 (NC shell + procest nav render) but then: **`TypeError: Cannot read properties of null (reading 'ce')`**. Sourcemap (`nosources-source-map` still gives file:line): `@vue/compat renderSlot` reads `currentRenderingInstance.ce` when the instance is **null**, called from `CnAppRoot.vue:543` (`<NcContent>` root) slot handling. = openspec **tasks 3.1** (the `Vue.extend`/`_Ctor` renderer workarounds in pageTypes.js/CnActionsMenu/CnPropertyValueCell) **+ 3.2** (2700-line Options/Composition hybrid). A slot invoked detached from its render instance → task 3.2 is the blocker to a fully-rendering app on Vue 3; the mocked component harness could NEVER surface this (it only mounts leaf components, never CnAppRoot's full shell).

**A/B method that proved it's Vue-3, not backend:** swap the ORIGINAL Vue-2 `js.prod.bak` back → same instance renders the FULL procest Dashboard with **0 console errors**. So the crash is a Vue-3 regression. ⚠️ the `/api/manifest` **500** on 8080 is a red herring / PRE-EXISTING OR drift: `Call to undefined method OpenRegister\...\ObjectService::searchObjects()` (procest PHP vs drifted OR install) — Vue-2 procest tolerates it. See [[or-objectservice-findall-signature-and-fake-drift]].

## 3. ✅ SOLVED — procest Dashboard fully renders on Vue 3 (prod bundle, 0 errors, 2026-07-19)

The `.ce`/null-instance crash was **DUAL VUE**, not a CnAppRoot bug. Five fixes (lib `19142b3c`, procest `ced83459d`, both on feat/vue-3 Codeberg):
1. 🔥🔥 **DUAL @vue/compat.** `vue$: '@vue/compat'` (bare) resolves to a DIFFERENT copy per importer — the aliased lib worktree has its own node_modules/@vue/compat, procest has its own. Two copies ⇒ two module-level `currentRenderingInstance` ⇒ CnAppRoot rendered with a null instance (renderSlot reads `currentRenderingInstance.ce`; resolveComponent warns "can only be used in render()" ×50). **Fix: pin `vue$` to ONE ABSOLUTE file** — `path.resolve(__dirname,'node_modules/@vue/compat/dist/vue.esm-bundler.js')`. Same trap for any stateful singleton when the lib is aliased from a worktree with its own node_modules.
2. **DUAL vue-router** (lib worktree shipped a different MAJOR) → `vue-router$` absolute pin. Else @nextcloud/vue's RouterLink ≠ `app.use(router)`'s → NcAppNavigationItem `<router-link>` v-slot `{href}` undefined.
3. 🔥 **`configureCompat({ RENDER_FUNCTION: false })` GLOBALLY.** MODE-2 default wraps EVERY render (incl. pure-v9 @nextcloud/vue) in `compatRender`, routing scoped-slot access through a compat proxy that drops props. All renders here are compiled Vue-3 renders, so false is safe. Per-component `compatConfig` does NOT reach deep children — must be global. (Then `vue-apexcharts@1` breaks: its Vue-2 `render(createElement)` needs the API false removes → swap CnChartWidget to `vue3-apexcharts`.)
4. Entry point Vue-2→Vue-3: `new Vue({render}).$mount()` → `createApp`; vue-router 3→4 (`createRouter`/`createWebHistory`, catch-all `/:pathMatch(.*)*`); pinia `app.use`; t/n via `app.config.globalProperties` (was `Vue.mixin`).
5. ⚠️ `--no-save` installs REVERT deps to package.json ranges — a later `npm install` pulled vue-router back to ^3. Update package.json THEN install.

Result: prod bundle, procest Dashboard = heading + 4 stat tiles + BOTH apexcharts + 6 tables + AI chat + tour, **0 console errors**; tour-close + Cases-nav click work. Iterate with DEV builds (20s vs prod 95s). 🔑 dual-Vue is the #1 gotcha migrating an app against a lib aliased from a sibling worktree.

## 4. Task 4.3 (v-model unification) — bigger than a rename (lib `7f01633e`)

The Cases/index pages throw `Cannot read properties of undefined (reading 'toString')`. 🔥 **v9 `NcInputField` renders `value: modelValue.value.toString()` UNGUARDED** — so every `NcTextField` needs a *DEFINED* model value, not merely `:value`→`:model-value`. An undefined/null model (or a v8 `:value` that leaves modelValue undefined) crashes the whole render. The Dashboard has no such inputs → renders clean; index pages (search + facet filters) are full of them. Ran the LIB codemod: **346 NC-input tags across 92 files** (lib `e784d7a6`), scoped to NC-input component tags only (regex over `<NcX ...>` opening tags; natives never touched). Ratchets: 0-collateral `git diff` (every ± line is only a value/checked→model-value flip) + `check:vue3-compile` **332/332**. v9 NcSelect emits `update:modelValue` (NOT `input`) — verified in dist. Edge case: radio-style NcCheckboxRadioSwitch keeps its OWN `:value` (radio value) alongside `:model-value` (group model) — don't convert that `:value`; the codemod created a duplicate `:model-value` in CnWorkspaceFilterWidget, hand-fixed. Codemod script lives in scratchpad `vmodel-codemod.py` (reusable for the app-side + openbuild). ⚠️ scripting-on-code was OK here ONLY as a sanctioned per-tag codemod WITH the sweep+diff ratchet, per ADR-066.

🔥🔥🔥 **THE INPUT-PAGE FIX = `configureCompat({ COMPONENT_V_MODEL: false })` — a ONE-LINE FLAG, not compat removal.** After the full lib rename, the Cases page still crashed at v9 `NcInputField`'s `value: modelValue.value.toString()` (NcInputField gets its model via **`useModel(__props,'modelValue')`** = the `defineModel()` runtime). Root cause: `@vue/compat` **MODE 2 defaults `COMPONENT_V_MODEL` ON**, which rewrites v-model to the Vue-2 `value`/`@input` convention — so defineModel components never receive `modelValue` → `modelValue.value` undefined → crash. **Disabling it (`configureCompat({ RENDER_FUNCTION: false, COMPONENT_V_MODEL: false })` in the app entry) FIXES it.** ✅ Live-verified: procest **Cases index page (search + 11 filters + data table + folder sidebar) fully renders on the PROD Vue-3 bundle, 0 errors, and typing in the search box works.** So the migration STAYS on `@vue/compat` — my earlier "must remove compat" call was WRONG (too pessimistic). Our own migrated bindings are explicit `:model-value` (post task-4.3 codemod) so the flag only helps. ⚠️ Any app entry that has input pages needs BOTH the v-model codemod AND `COMPONENT_V_MODEL: false`. Full compat set so far (procest main.js): the two flags above + the 5-fix chain (§3). 🔑 Next: app-side procest v-model sweep (360 sites, reuse `vmodel-codemod.py`) + openbuild churn; compat removal (task 6.1) reverts to being the eventual finale, NOT a prerequisite.

🔑 Live-build-on-8080 = the only way to catch full-app Vue-3 render regressions; component harness is necessary but not sufficient. Related: [[apphost-bootstrap-load-order-kills-listeners]], [[manifest-widgetkey-phantom-and-renderer-bypass]].

## 5. ✅ BOTH apps live on Vue 3 (prod, 0 errors, 2026-07-19) — procest `68a784c77` + openbuild `4243e456`

Codemod ran line-ending-preserving (`open(p, newline='')` — procest .vue are mixed CRLF/LF; a text-mode run normalized CRLF→LF = whole-file diffs, reverted). Lib `e784d7a6` (346 tags), procest app-side (217 tags/68 files), openbuild (128 tags/22 files) — each ratcheted by 0-collateral diff + build. Reusable `vmodel-codemod.py` in scratchpad.

**procest** (Playwright, prod): Dashboard + Cases index (search/filters/table) + **Create Case form (16 inputs, comboboxes wired, typed in Title)** + Settings — 0 errors. **openbuild** (prod): Dashboard w/ real data (30 apps / 101 versions), nav, tour — 0 errors.

🔥🔥 **openbuild gotcha — it built against the PUBLISHED Vue-2 `dist/esm`, not the migrated src.** openbuild webpack HARDCODED `localLib = ../nextcloud-vue/src` (sibling checkout, NOT the feat/vue-3 worktree) with a **semver gate** that fell back to `node_modules/@conduction/nextcloud-vue/dist/esm` (the OLD Vue-2 compiled bundle — 45 `$scopedSlots`) → v9 `NcContent`'s `ensureValidVNode` crashes **`vnodes.some is not a function`** (compat slot returns a single vnode; pure-v9 consumer wants an array). 🔑 `$scopedSlots` in the BUNDLE but 0 in SOURCE = building against dist, not src. **Fix: app webpack must honor `LOCAL_LIB_PATH` AND bypass the semver gate when it's set** (procest did; openbuild didn't). Verify: built bundle `grep -c dist/esm` and `grep -c '\$scopedSlots'` = 0.

**openbuild builder.js** = 2nd entry point, same conversion + vue-router 3→4 `router.matcher = fresh.matcher` (no v4 equiv) → `for (const r of routesFromManifest(m)) router.addRoute(r)`.

**Deploy note:** openbuild lives under `openregister/custom_apps/openbuild` (www-data-owned, NOT host-writable like `apps-extra/procest`) → deploy via `docker cp js → nextcloud:.../js.new` + `docker exec -u root chown www-data + mv`; back up `js.vue2-bak` inside the container. ⚠️ Codeberg SSH hits the [[codeberg-ip-abuse-governor]] after many pushes (connection closed) — wait it out; commits are local.

🔑 Compat straddle PROVEN end-to-end for a data app (procest) AND the builder (openbuild). Remaining = remove `@vue/compat` (`.sync`/`$set`/`filters` codemods) + publish `2.0.0-alpha` under `vue3` — an optimization; both apps already run on compat.

## 6. ✅✅ @vue/compat REMOVED — both apps on PURE Vue 3 (2026-07-19)

The finale (ADR-066 task 6.1). Lib `1c8f8645`+`4f9fe78d`, procest `8e5d23bac`, openbuild `e29038be` — all feat/vue-3.

**Codemods (each ratcheted by the pure-Vue-3 compile sweep + build + live test):**
- 🔥 **$set/$delete** (lib 376, procest 15, openbuild 9): balanced-paren codemod (`set-codemod.py`), regex is unsafe on nested-paren value args. `this.$set(o,k,v)` → `o[k]=v` UNWRAPPED (NOT `(o)[k]=v` — a leading `(` makes ASI merge it into the previous line as a call → "Invalid left-hand side"). `$set` nested in a converted outer `$set`'s callback isn't reached — hand-fix. obj is always a member expr (never a ternary) so unwrapped is precedence-safe.
- **.sync → v-model** (lib 56, procest 36, openbuild 18): v9-GATED — `checked/value.sync` → `v-model=` (they're the DEFAULT modelValue in v9), named props (open/shown/active/…) → `v-model:prop=`.
- **Vue.observable→reactive, Vue.set→assignment, .native removed, functional:true→render(), $scopedSlots→$slots.**
- 🔥 **$listeners** — Vue 3 MERGED it into $attrs. `this.$listeners.X` → `this.$attrs[handlerKey]` (`refresh`→`onRefresh`, `'widget-refresh'`→`'onWidget-refresh'`, `'update:placement'`→`'onUpdate:placement'`). `v-on="$listeners"` → remove where the el already `v-bind="$attrs"`; else `v-bind="{ ...X, ...$attrs }"` + `inheritAttrs:false`.
- **Entry points**: `new Vue({render}).$mount()` / `Vue.extend(X)+new View({pinia,propsData}).$mount(el)` → `createApp(X,props)+app.use(pinia)+app.config.globalProperties.t/n+app.mount(el)`. procest had ~10 entries (main+7 dashboard widgets+settings+emailSettings); openbuild main+builder+settings. `Vue.directive('tooltip',Tooltip)` → no-op (v9 dropped Tooltip; lib uses :title). h(X,{props:{…}}) render fns → h(X,{…flat}).

**The flip** (per app): webpack `vue$` → `node_modules/vue/dist/vue.runtime.esm-bundler.js` (ONE absolute, dedup); REMOVE the vue-loader `compatConfig`; main.js/builder.js REMOVE `configureCompat()`. Lib `rollup.config.vue3.mjs`: drop the `compatConfig` from the vue() plugin.

🔥🔥 **PURE VUE 3 SURFACES BUGS COMPAT HID.** The compile sweep passed 332/332 with NO compatConfig, yet the pure-Vue-3 openbuild RUNTIME still crashed on `$listeners` (compat shimmed it; the sweep only checks compile, not runtime). ⇒ after removing compat you MUST re-run the live app, not just the sweep. Verify the built bundle: `grep -c '\$scopedSlots\|\$listeners\|configureCompat\|dist/esm'` = 0.

**Live-verified on PURE Vue 3, 0 console errors:** procest Dashboard + Cases index + Create-Case form (16 inputs, typed Title) + Settings; openbuild Dashboard (30 apps/101 versions) + nav. Both build "compiled successfully". Publish: bump lib → 2.0.0-alpha.0, `npm run build:vue3` (rollup, now no compat), `npm publish --tag vue3` (npm auth = info-conduction; consumers track latest/beta so vue3 is opt-in-safe).

## 🔥🔥 Rebuilding procest against the Vue-3 lib source — TWO build traps (2026-07-22)

To bundle a src change (e.g. manifest edit) into procest's js/ while building against the **migrated lib SOURCE** (`LOCAL_LIB_PATH=/home/rubenlinde/flow-worktrees/nextcloud-vue-vue3/src`):

1. 🔥🔥 **`prebuild = vue-demi-switch 2.7` SABOTAGES `npm run build`.** procest's package.json prebuild/predev/prewatch all run `vue-demi-switch 2.7` → every `npm run build` flips vue-demi to **Vue 2.7** right before webpack → build dies with ~23 `vue-demi`/`pinia`/`@vueuse` "export not found" errors (it targets Vue-2 APIs). The migration builds by invoking webpack **DIRECTLY** to bypass prebuild. Recipe: `./node_modules/.bin/vue-demi-switch 3 vue` (in BOTH procest AND the lib worktree), then run webpack direct — but `webpack` alone yields "Building undefined undefined" + `ERR_INVALID_ARG_TYPE path undefined` because it reads `npm_package_*`; so set them: `env NODE_ENV=production npm_package_name=procest npm_package_version=0.1.0 LOCAL_LIB_PATH=… ./node_modules/.bin/webpack --config webpack.config.js`. Also the lib worktree needs `vue3-apexcharts`+`apexcharts` installed (`npm i --no-save --legacy-peer-deps`; CnChartWidget imports it and webpack resolves the lib's imports from the LIB's node_modules, not procest's — installing only in procest doesn't help). Careful: an `npm install` in the lib worktree re-resolves + can EMPTY `vue-demi/lib/` → `vue-demi-switch 3` repopulates it.

2. 🔥🔥 **Terser OOMs (not a Terser bug) — the "build hangs forever" cause.** `LOCAL_LIB_PATH` INLINES the entire ~nc-vue lib into one bundle → **26 MB unminified**; Terser holds that whole AST and OOMs on Node's default ~2 GB old-space → hangs indefinitely (ran all night, 0 progress). FIX: `NODE_OPTIONS="--max-old-space-size=8192"` → prod build completes in ~101 s, emits the normal ~8.4 MB minified bundle. Alternatives: **dev build** `NODE_ENV=development` (no Terser, ~18 s, 26 MB — fine for e2e/live verify), or build against the **published** `@conduction/nextcloud-vue@2.0.0-alpha` (vue3 tag, pre-minified dist → small bundle, Terser trivial) instead of LOCAL_LIB_PATH. The inlining is a dev-only convenience for iterating on unpublished lib source; real CI/prod builds against the published lib.

**procest#674 FIXED + live-verified (commit 67f661a20):** CaseEmailTab.vue was imported+registered in registry.js but referenced by NO manifest tab → orphaned. Added `{id:"email",label:"Email",icon:"EmailOutline",component:"CaseEmailTab"}` to `pages[CaseDetail].config.sidebar.tabs`. Sidebar now shows History/Version history/Notes/Sharing/**Email**; the Email tab mounts CaseEmailTab (Email Communication / Compose Email / empty state) on pure Vue 3.
