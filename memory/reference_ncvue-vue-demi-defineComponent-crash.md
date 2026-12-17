---
name: ncvue-vue-demi-defineComponent-crash
description: "nc-vue build — a whole consuming app goes blank with \"X.defineComponent is not a function\" (vue-codemirror6/vue-demi variant mis-resolution); fix = pin vue-demi to lib/v2.7 in rollup"
metadata:
  node_type: memory
  type: reference
  originSessionId: 5f4c7350-103d-4b93-b75a-4aae945e7641
  hub: hub_build-deps-e2e
  visibility: public
---

**Symptom:** a consuming app (openbuild builder) mounts BLANK with console `TypeError: <minified>.defineComponent is not a function`. Source-mapping the crash lands in **vue-codemirror6's** top-level `var CG = mG.defineComponent({name:"CodeMirror",...})` — i.e. `mG` (vue-demi) has no `defineComponent`. Any component pulling `CnJsonViewer`/CodeMirror into the synchronous graph evaluates this at mount → the whole SPA dies before first render (not just that widget).

**Root cause:** vue-demi ships multiple **nested** copies (`node_modules/{vue-codemirror6,pinia,@vueuse/*}/node_modules/vue-demi`) and a version-switch that picks a variant into `lib/index.*`. Two ways it goes wrong when bundled by nc-vue's rollup + re-bundled by a consumer's webpack:
1. the Vue-2.6 variant genuinely lacks `defineComponent`;
2. vue-demi's `lib/index.cjs` re-exports Vue's named exports via a **runtime** `Object.keys(require('vue')).forEach(...)`, which DROPS `defineComponent` when the external `vue` is provided as a bare constructor (interop-shape-dependent → non-deterministic across builds; a rebuild can flip a working bundle to broken with no source change).

The pre-existing `resolve-vue-demi-cjs` rollup plugin redirected vue-demi `lib/index.mjs → lib/index.cjs` to fix an *earlier* `Vue.util.warn` crash — but the `.cjs` is exactly what drops `defineComponent`.

**Fix (rollup.config.js, this repo runs Vue 2.7):** change that plugin to pin every vue-demi copy to its **`lib/v2.7/index.mjs`** variant instead of `lib/index.cjs`. v2.7/index.mjs does `import Vue from 'vue'; export * from 'vue'` — a STATIC re-export, so rollup re-exports Vue 2.7's `defineComponent` (& friends) correctly regardless of consumer interop shape, and `import Vue from 'vue'` (2.7 ESM default = constructor) keeps `Vue.util.warn` working. Regex: `resolved.id.replace(/lib[/\\]index\.(mjs|cjs|js)$/, 'lib/v2.7/index.mjs')`, guarded by `fs.existsSync`. Verify: after rebuild, `grep -c "Object.keys(VueModule)" dist/nextcloud-vue.esm.js` should be **0**.

**Debugging technique that cracked it:** `node -e` over the built bundle to find `/([A-Za-z_$][\w$]*)\.defineComponent\s*\(/` receivers, then `src.slice(idx-180, idx+120)` around `mG.defineComponent` revealed `name:"CodeMirror"` → vue-codemirror6 → vue-demi. Char offsets in the minified stack trace are unreliable; grep the call-site pattern instead.

Also in this build area: [[ncvue-cnmapwidget-barrel-and-lazy-chunk]] (leaflet lazy chunk + OSM tiles + CSP), and leaflet.css images — CnMapWidget statically imports `leaflet/dist/leaflet.css`; postcss inlines it into `nextcloud-vue.css` with relative `url(images/marker-icon.png)` refs that a consumer webpack can't resolve against OUR dist. Fix = a rollup `writeBundle` plugin copying `node_modules/leaflet/dist/images/*` → `dist/images/` (do NOT externalize the CSS — a top-level bare `import 'leaflet/dist/leaflet.css'` in the esm broke the consumer build differently). Seen 2026-07-11 building CnObjectGeoWidget.
