---
name: ncvue-beta165plus-vue27-interop-break
description: nc-vue beta.165+ crashes Vue-2.7 consumers at mount (vue-codemirror6 Vue.util.warn + password-confirmation axios); why pipelinq is pinned at beta.164
metadata:
  node_type: memory
  type: reference
  originSessionId: 40412946-3328-4160-9f94-0bcab22ace58
  hub: hub_build-deps-e2e
  visibility: public
---

nc-vue **beta.165+** cannot be consumed by a Vue-2.7 app (pipelinq, and likely opencatalogi/procest/launchpad) without extra webpack interop work — this is why **pipelinq is pinned at `^1.0.0-beta.164`** (its committed baseline is even older, beta.157; working-tree WIP had bumped to 164). Jumping 164→171 surfaced a cascade:

1. **Build-time** — nc-vue's CJS dist now `require()`s `@nextcloud/files` (CnRelatedObjectsWidget file integration, added ~165), which pulls `@nextcloud/paths` + `@nextcloud/notify_push`. Both are `type:module` ESM shipping ONLY the `import` export condition → webpack 5's CJS resolver fails: `"." is not exported under the conditions ["require",...]`. Fix mirrors the existing `@nextcloud/axios$` alias in pipelinq webpack.config.js: `resolve.alias['@nextcloud/paths$'] = .../paths/dist/index.mjs` and `['@nextcloud/notify_push$'] = .../notify_push/dist/index.js`. (Cleared the build errors.)

2. **Runtime crash A** — `TypeError: Cannot read properties of undefined (reading 'warn')` at nc-vue dist init. Source: **`vue-codemirror6@^1.4.3`** (dep of `CnJsonViewer`, added ~165) does `import * as Vue from 'vue'; Vue.util.warn`. Vue 2.7's ESM build (`vue.runtime.esm.js`, what webpack picks via the `module` field) exports `h`/`defineComponent` as named exports but NOT `util` → `Vue.util` undefined → crash. Aliasing `vue$` → `vue/dist/vue.runtime.common.js` did NOT fix it in one attempt (the `import *` namespace interop still didn't surface `util`); needs more work (proper Vue-2.7 interop shim for vue-codemirror6, or lazy-load CnJsonViewer, or fix in nc-vue).

3. **Runtime crash B** — `addPasswordConfirmationInterceptors reading 'request'` (undefined axios) from `@nextcloud/password-confirmation` (nc-vue dep ≥ some beta; absent entirely in 164). Same ESM-exports/axios interop family.

**Net:** delivering a nc-vue fix to pipelinq is NOT a 2-line change — any beta ≥165 is a real compatibility project (Vue-2.7 ⇄ Vue-3-oriented deps). The proper fix belongs in **nc-vue** so its dist works under Vue 2.7 for all consumers, OR each consumer's webpack needs interop aliases + a vue-codemirror6 shim. [[openregister-build-deps-legacy-peer]] [[vue27-pinia-vueuse-pin]] [[ncvue-app-lib-resolution-and-beta-publish]]

**Install-churn hazard:** downgrading nc-vue via a single `npm install @…@164` after installing 171 leaves an inconsistent tree (leftover password-confirmation/files) → the 164 rebuild ALSO crashed until a full `npm install` reconciled it. Always full-`npm install` (or `npm ci`) after a version bounce, then `rm -rf node_modules/.cache` before rebuild.

**Icon fix status (2026-07-11):** the sidebar white-icon bug (CnAppNav `CSS_ICON_TO_MDI` gap) IS fixed in nc-vue and **published as beta.171, then beta.172** (manual worktree publish from origin/beta, git tags pushed to Codeberg). See [[nc34-icon-contrast-header-and-appstore]] for the related NC-header/appstore variant.

**beta.172 = beta.171 icon bridge + TWO nc-vue-side interop fixes** (built from clean origin/beta + a 4-file patch; do NOT build from the feat/index-list-folder-onto-beta working tree — its uncommitted WIP adds a Leaflet `url(images/*.png)` CSS ref that breaks consumer css-loader):
- **vue-demi crash (Vue.util.warn)** — rollup.config.js `resolve-vue-demi-cjs` plugin redirects every `vue-demi` import to its `lib/index.cjs` (guarded `VueModule.default || VueModule`) instead of the unguarded `lib/index.mjs`. Verified in dist: `VueModule.default || VueModule` ×3.
- **axios crash (`reading 'request'`)** — useAppInstaller.js now `import * as axiosModule` + `const axios = axiosModule.default || axiosModule`. Verified: `axios__namespace.default || axios__namespace` ×1.

**STILL BLOCKED — third interop head (2026-07-11):** with those two fixed, pipelinq consuming beta.172 next crashes on **`Vue.observable is not a function`** — from **pinia's own vue-demi** (pinia is EXTERNAL to nc-vue, bundled by the consumer from its own node_modules, so nc-vue's rollup guard can't reach it). Consumer-side `vue$` → `vue/dist/vue.runtime.common.js` (CJS build, exposes all statics) was tried in pipelinq webpack but did NOT resolve it in one pass — the `D.observable` call sits in the nc-vue chunk (×7), suggesting a dual-vue / resolution subtlety still unsolved. **Net: pipelinq STILL cannot fully run nc-vue ≥165; icon fix NOT live in pipelinq.** Getting there is a consumer-side vue-resolution project (pinia/vue-demi), not just nc-vue.

**pipelinq restored** to its committed baseline (beta.157, pre-CodeMirror) via `git checkout package.json/lock/webpack.config.js` + `npm ci` + rebuild — mounts clean (48 nav entries). Its uncommitted WIP bump to beta.164 was lost in the churn (157 and 164 both pre-CodeMirror / both work).

**SOLVED the consumer-side vue-resolution (2026-07-11, later):** the `util.warn`/`observable`/`defineComponent` crashes ALL reduce to one thing — vue-demi variants (nc-vue's bundled ones AND the consumer's own pinia/@vueuse copies) do `import Vue from 'vue'; Vue.<static>`, which compiles in nc-vue's CJS dist to a bare `require('vue').<static>`. That is `undefined` whenever the consumer resolves `vue` to its ESM build (`vue.runtime.esm.js`, picked via the `module` field), because the ESM namespace has none of Vue's static methods. **FIX = pipelinq webpack `vue$` alias must point at the CONCRETE CJS build file, not the package dir and NOT the `vue.runtime.common.js` switcher:**
```js
'vue$': isDev
  ? '.../node_modules/vue/dist/vue.runtime.common.dev.js'
  : '.../node_modules/vue/dist/vue.runtime.common.prod.js',
```
The 173-byte `vue.runtime.common.js` switcher (`module.exports = require('./prod')`) FAILS — webpack's default-import interop can't see the constructor through that re-export indirection (crash persists). The concrete file ends `module.exports = <Vue constructor>` and resolves cleanly. VERIFIED: this made util.warn + observable disappear (pipelinq mounted past them).

**Full consumer-side recipe to run nc-vue ≥165 (pipelinq webpack), each verified needed:** (1) `vue$` → concrete CJS build (above); (2) `@nextcloud/paths$` → `dist/index.mjs`, `@nextcloud/notify_push$` → `dist/index.js` (ESM-only exports gate); (3) `vue-demi$` → `lib/v2.7/index.mjs` (mirror nc-vue's fix for the consumer's pinia/@vueuse copies); (4) axios default-unwrap — nc-vue's `axiosModule.default||axiosModule` guard (in beta.174+) OR a pipelinq shim `module.exports = require('@nextcloud/axios/dist/index.cjs').default` (⚠️ the shim pulled @nextcloud/files → needs `resolve.fallback:{stream:false}`); (5) `@nextcloud/files` may need `resolve.fallback:{stream:false}`. NOT all applied+committed — pipelinq was RESTORED to beta.157, so these live only in this memory + the session transcript.

## ✅ DELIVERED 2026-07-12 — white sidebar icons FIXED + LIVE in pipelinq

**nc-vue `1.0.0-beta.175`** (published from a clean origin/beta worktree + 3-file patch; git tag pushed) = origin/beta(#155, which already had v27 + leaflet) **+ the CnAppNav icon bridge + the useAppInstaller axios guard**. Landed on `beta` via **PR #158** (`fix/nav-icon-bridge-and-axios-interop`, 150 tests green).

**✅ RESOLVED — PR #158 merged to `beta`, and `1.0.0-beta.177` published from that merge (git tag pushed). beta.177 is now the `beta` channel head and carries ALL FOUR fixes** (icon bridge ×1, axios guard ×1, v27 `Object.keys(VueModule)`=0, leaflet 5 images). **pipelinq is on `^1.0.0-beta.177`** — the exact-pin to 175 is lifted; the channel is safe again.

**Historical drift trap (now moot):** a parallel session had published **beta.176 WITHOUT the icon bridge or axios guard** (both grep to 0), cut before #158 merged — a `^1.0.0-beta.175` range would have resolved to 176 and silently regressed. Lesson: after a manual out-of-band beta, verify the NEXT beta still greps for your fix before letting a caret range float.

**Channel is durable now:** because PR #158 merged into `beta`, every subsequent beta carries the fixes — verified on **beta.178** (icon bridge ✓, axios guard ✓, v27 ✓). So a `^` range is safe again; pipelinq runs `^1.0.0-beta.177` → resolves to 178, live-verified.

**pipelinq consumer fixes — committed on `fix/ncvue-beta177-vue27-interop`, PR Conduction/pipelinq#368 → development** (webpack.config.js + build/nextcloud-axios-default.cjs):
1. `vue$` → **concrete** CJS build (`vue.runtime.common.{dev,prod}.js` per `isDev`) — the single most important fix.
2. `@nextcloud/paths$` → `dist/index.mjs`; `@nextcloud/notify_push$` → `dist/index.js`.
3. `vue-demi$` → `lib/v2.7/index.mjs`.
4. `@nextcloud/axios$` → `build/nextcloud-axios-default.cjs`, a shim doing `module.exports = require('../node_modules/@nextcloud/axios/dist/index.cjs').default || mod`. **Must use a RELATIVE path** — the `@nextcloud/axios/dist/index.cjs` package subpath hits the exports-gate. A plain alias to dist/index.cjs is NOT enough: it hands over the namespace, which nc-vue's `_interopNamespaceDefault` double-wraps so `.interceptors` is undefined.
5. `resolve.fallback = { stream: false }` (@nextcloud/files pulls Node `stream`).

**VERIFIED LIVE:** app mounts (46 nav entries, 0 console errors); `mdiIconComponent()` returns an MDI component for all 8 formerly-white icon classes (was `null`); all 7 formerly-white top-level group icons (Sales, Operational, Point of Sale, Product catalog, Reports & Compliance, Customer Support, Marketing) render navy `rgb(2,22,46)`.

---
**Historical (superseded):** icons live in pipelinq requires ONE nc-vue beta with BOTH the v27 vue-demi fix (beta.173 has it) AND the icon-map + axios guard (only beta.172 has icon, with the OLD broken cjs vue-demi). beta.172's cjs vue-demi drops `defineComponent` under a constructor-vue → do NOT ship it. Publish **beta.174 = origin/beta + {v27, leaflet, icon-map, axios-guard}** (all 4 in the nc-vue working tree, but ⚠️ a PARALLEL session is actively churning nc-vue — v27/leaflet plugins appeared then reverted, maintenance mode toggled — so coordinate before publishing to avoid collision). Then pipelinq needs the full webpack recipe above. nc-vue working-tree fix edits (CnAppNav icon + useAppInstaller axios + spec) remain UNCOMMITTED on feat/index-list-folder-onto-beta.
