---
name: ncvue-css-entry-sideeffects-drops-scoped-and-leaflet
description: "nc-vue's ESM barrel CSS import is tree-shaken away (dist/esm/index.js isn't in sideEffects) — consumers lost ALL scoped component CSS + Leaflet's vendor CSS. Fixed in"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6852ba40-298d-42fe-93cf-b0cde416470d
  hub: hub_build-deps-e2e
  visibility: public
---

**Symptom that led here (2026-07-12):** a detail page's map widget rendered a `.leaflet-container` **33,554,394 px** tall (2²⁵) with **32,768 tiles** and ~196 console errors (`Map container not found`). Filed as ncvue **#169**, resolved by **#171**, verified on **beta.190**.

**Root cause:** `package.json#sideEffects` lists `**/*.css`, `**/*.vue` and a few registration files — but **not `dist/esm/index.js`**. webpack therefore treats the ESM barrel as side-effect-free and, when a consumer imports *named* components (`import { CnDetailPage } from '@conduction/nextcloud-vue'`) rather than the namespace, it skips the module entirely — including its `import './nextcloud-vue.css'` banner. Meanwhile `css/index.css` only re-exported `src/css/index.css`, which carries just the **unscoped globals**. So the compiled stylesheet (scoped SFC styles + Leaflet vendor CSS) never reached the browser.

**Why it presents as a map bug:** Leaflet's CSS is what makes `.leaflet-pane` `position: absolute`. Without it the panes are `static`, every pane and tile lands in normal flow, the container's auto height becomes the sum of a tiled world map, Leaflet measures that absurd viewport and renders tiles for it. Everything else merely looked "a bit off" (scope attributes with no matching rules → flex containers silently falling back to `display: block`), so the map is the loud symptom of a library-wide CSS loss.

**Fix (#171):** `css/index.css` now `@import '../dist/nextcloud-vue.css'` — the built superset (rollup's postcss `extract` folds `src/css/index.css` in alongside every component's scoped block).

**Diagnostic that nails it fast:** in the browser, count CSSOM rules matching `.leaflet-pane` / `.leaflet-container`, and read `getComputedStyle(document.querySelector('.leaflet-pane')).position`. `0 rules` + `static` = the stylesheet never arrived. Don't chase the map CSS — check whether the *library's* stylesheet is loaded at all (a unique **scoped** selector like `.cn-related-objects-widget__count[data-v-…]` is the honest probe; unscoped `.cn-table-container` also lives in `src/css/`, so it proves nothing).

**Consumers aliasing to `../nextcloud-vue/src` bypass all of this** — vue-loader compiles the scoped styles in-app with matching hashes. Only npm-installed consumers were hit.

Related: [[ncvue-chunked-esm-unconsumable]], [[ncvue-sideeffects-vue-scoped-css-dropped]], [[openbuild-webpack-publicpath-custom-apps]].
