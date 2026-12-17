---
name: ncvue-sideeffects-vue-scoped-css-dropped
description: "nc-vue package.json sideEffects missing \"**/*.vue\" → webpack drops SFC scoped-style modules entirely in source-alias consumer builds (component renders unstyled)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 950c9d41-d888-4dd2-8418-b67f2d92c239
  hub: hub_build-deps-e2e
  visibility: public
---

Symptom (procest 2026-07-10): whole component renders with ZERO styles — e.g. `CnWalkthrough` tutorial overlay as plain block text inside the flex content area, squeezing the dashboard to half width. DOM has `data-v-<hash>` but NO stylesheet anywhere contains that hash (distinct from the dup-copy hash-miss where a rule exists under a different hash — see [[ncvue-scoped-css-dup-bundle-hash-miss]]).

Root cause: nc-vue `package.json` `sideEffects` listed `**/*.css` + widget-registration JS but NOT `**/*.vue`. When a consumer builds against the sibling-source alias (`../nextcloud-vue/src`), vue-loader's generated `?vue&type=style` import is a pure side-effect import on a `.vue` resource → webpack tree-shakes it. With procest's 10 entries sharing one enforced `shared-nc-vue` chunk, webpack's per-runtime `if("main"==n.j)` conditions made it inconsistent per component. Telltale in bundle: `normalizeComponent(..., null, "<hash>", null)` (style-inject slot null) and hash appears only once.

Fix: add `"**/*.vue"` to nc-vue `package.json` `sideEffects` (mirrors prior widen-sideEffects fix 680a721c), full `npm run build` in the consumer. Published-npm consumers (pipelinq) were never affected — precompiled dist JS + dist CSS hashes match by construction.

Diagnosis tips: styles injected via JS (style-loader), so no CSS 404s — check `[...document.querySelectorAll('style')].some(s => s.textContent.includes('<data-v-hash>'))`. Beware two red herrings: (1) minified bundle = 1 line so `grep -c` counts lines not occurrences; (2) dev instance serves unversioned app JS — verify freshness via `performance.getEntriesByType('resource')` transferSize (0 = cache) and fetch `{cache:'no-store'}`; hard-bypass with CDP `Network.setCacheDisabled` + `clearBrowserCache`. [[dev-instance-unversioned-js-stale-bundle]]
