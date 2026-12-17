---
name: webpack-vue
description: "Webpack / Vue 2 Build Notes"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  visibility: public
---
# Webpack / Vue 2 Build Notes

## Nextcloud Webpack-Vue Config
- `@nextcloud/webpack-vue-config@^6.0.1` → 6.3.2, accepts vue-loader 15 (Vue 2) and 17 (Vue 3)
- Pin `vue-loader`: `"^15.11.1 <16.0.0"` to prevent Vue 3 loader
- Add `webpack` + `webpack-cli` as explicit devDeps (peer deps of webpack-vue-config)
- No `--legacy-peer-deps` — breaks auto-install of peer deps like `node-polyfill-webpack-plugin`
- Docker volume mounts require `docker compose up -d` (not just `restart`)

## @conduction/nextcloud-vue Alias Deduplication
Apps using `'@conduction/nextcloud-vue': '../nextcloud-vue/src'` MUST also alias:
- `vue`, `pinia`, `@nextcloud/vue` → app's own `node_modules/` copies

Without this: dual Pinia (`_s` error), dual Vue (blank page from broken reactivity).

- `webpackConfig.plugins` MUST use `= [new VueLoaderPlugin()]` (replace, NOT `.push()`) — duplicate VueLoaderPlugin renders empty `<div>`
- `"sideEffects": true` in package.json — `["*.css", "*.vue"]` tree-shakes barrel `.js` modules breaking style chain
- Affected apps: procest, pipelinq
- Nextcloud Entity uses `__call` magic — `method_exists($entity, 'getSlug')` returns FALSE; use `is_object()` only

## Moved from MEMORY.md 2026-07-12 (compaction)
- [Consumer splitChunks defeats nc-vue lazy chunks](reference_consumer-splitchunks-defeats-ncvue-lazy-chunks.md) — `chunks:'all'` hoists async imports eagerly → use `chunks:'initial'` + `publicPath:'auto'`.
- [Parallel webpack builds OOM → containers restart](reference_parallel-webpack-builds-oom-restart-containers.md) — concurrent 8GB builds crashed postgres; a KILLED build wipes `js/`; use `bash .github/dev-up.sh`.

## Moved from MEMORY.md 2026-07-16 (compaction) — nc-vue / dashboard / openbuild build gotchas
- nc-vue — [manifest](reference_ncvue-manifest-app-ui-gotchas.md) · [v2 chrome](reference_manifest-v2-renderer-chrome-gap.md) · 🔥 [`version-info`=BUNDLED not live-fetched](reference_manifest-settings-version-info-widget-unavailable.md) · [dash](reference_ncvue-dashboard-chrome-and-build-alias.md) · [currency](reference_ncvue-config-token-currency-crash.md) · [pinia](reference_vue27-pinia-vueuse-pin.md) · [slots](reference_adr036-kind-agnostic-slot-resolver.md) · [CnDataTable](reference_ncvue-cndatatable-universal-list-widget.md) · [lib-res](reference_ncvue-app-lib-resolution-and-beta-publish.md) · CSS [data-v](reference_ncvue-scoped-css-dup-bundle-hash-miss.md)/[sideEffects](reference_ncvue-sideeffects-vue-scoped-css-dropped.md) · [rebuild all](reference_ncvue-fix-needs-every-consumer-rebuilt.md).
- ⚠️ [nc-vue chunked-ESM broke consumers 2 ways](reference_ncvue-chunked-esm-unconsumable.md) — breaks on next CLEAN INSTALL; `@nextcloud/files` real dep since beta.213; publicPath half fixed only in openbuild.
- 🔥 nc-vue CSS entry tree-shaken ([a](reference_ncvue-css-entry-sideeffects-drops-scoped-and-leaflet.md), [b](reference_ncvue-css-entry-shipped-no-scoped-styles.md)) — guard `check:css-entry`. · ⚠️ [stale compiled validator](reference_ncvue-jest-globalsetup-compiled-validator.md): `pretest` covers `npm test` NOT `npx jest`.
- Dashboard widgets — [tree-shake/chunk-CSS](reference_ncvue-dashboard-widget-tree-shake-and-chunk-css.md); [slots](reference_dashboard-custom-widget-slots-placement.md); [dateRange](reference_dashboard-daterange-and-gate-conventions.md); [detail-page](reference_detail-page-widget-resolution.md). · [Leaflet CSP img-src per tile host](reference_leaflet-map-csp-and-tiles.md).
- 🔥 [index headerActions ≠ dashboard headerActions; Add CTA opens GENERIC form](reference_manifest-index-headeractions-and-form-dialog-slot.md) — index `handler:navigate`, dashboard `type:open-form`; icon renders as plain text in generic form; override via `#form-dialog` slot (NOT createOverride).
- 🔥 [Build virtual apps THROUGH MCP](reference_openbuild-mcp-app-building-tools.md) — OR `/api/mcp` owns 8 virtual-app tools; reuse `Mcp-Session-Id`.
- OpenBuild — [virtual apps](reference_openbuild-virtual-app-no-local-rebuild.md) · [deploy](reference_openbuild-deploy-path-and-cachebust.md) · [publicPath](reference_openbuild-webpack-publicpath-custom-apps.md) · [hosts](reference_openbuild-builder-hosts-and-datasources.md) · [CI gates](reference_openbuild-ci-gates-and-phpunit-83.md) · [nav xsd](reference_apphost-nav-route-infoxsd.md) · [DI collision](reference_apphost-settingsservice-di-collision.md).

## Moved from MEMORY.md 2026-08-03 (frontend/licensing gotchas)
- 🔥🔥 [Duplicate NC route name → later SILENTLY displaces earlier](reference_nc-duplicate-route-name-collision-needs-postfix.md) — Fix=`'postfix'`.
- 🔥 [`objectStore.getCollection()` returns ENVELOPE `{results,…}` not array](reference_ncvue-getcollection-returns-envelope-not-array.md) — blank screen.
- ⚠️🔥🔥 [CORRECTED: my kebab-`@update:model-value` rule was WRONG — casing is irrelevant](reference_ncvue-usemodel-kebab-listener-silently-dead.md) — the real defect is the **NAME**: v9 uses `modelValue`, not `value`; a plain `:value` on `NcInputField` renders **NO `<input>`**. ⚠️ `NcSelect` v9 emits `update:modelValue`, NOT `input`/`change`.
- 🔥🔥 [gridstack DUAL-PACKAGE → every dashboard item 0px wide, ZERO errors](reference_gridstack-dual-package-zero-width-items.md) — 🔑 **heights right + widths zero = version split** (height=JS, width=CSS). Any dep whose CSS+JS must agree is a PEER dep.
- 🔥🔥 [vue3 ESLint preset "unadoptable" = mis-wired parser; Vue 3 prop `default()` has NO `this`](reference_vue3-eslint-preset-parser-and-prop-default-crash.md) — bare-string `parserOptions.parser` → 379 bogus errors. ⚠️ NEVER `--fix` with `v-on-event-hyphenation`. 🔑 a flat-config `files` glob **ENROLS** paths, not just scopes them.
- 🔥🔥 [PUBLISHED nc-vue vue3 dist CRASHES at runtime; LOCAL_LIB source build works](reference_ncvue-published-dist-vue-runtime-bug.md) — RUN the bundle don't grep it.

## ⚠️🔥🔥 npm 11 silently PRUNES cross-platform optional deps from the lockfile (2026-08-04)

Running `npm install --package-lock-only` under **npm 11** on a repo whose `engines` require
**npm ^10** deleted **68 `@esbuild/*` optional entries — a 1368-line deletion** — which would
break `npm ci` on macOS / Windows / other architectures. Under **npm 10 the same command produces
a 5-line diff**.

🔑🔥 **Check `engines.npm` before running any lockfile-mutating command, and read the diff SIZE.**
A dependency bump whose lockfile diff is three orders of magnitude larger than the change is the
tell. Caught by an agent that reset and redid it under the right npm.

🔑 **`npm ci` cannot update a lockfile** — it installs *from* it and errors when it disagrees with
`package.json`. To move a pin: `npm install --package-lock-only`, then `npm ci` to verify. (I gave
an agent the wrong instruction here.)

⚠️ **`.npmrc` `min-release-age` blocks fresh versions.** zaakafhandelapp sets `min-release-age=1`
(days); `@conduction/nextcloud-vue@3.0.0-vue3.4` was 13.3h old → plain `npm install` fails with
**`ETARGET`**. Override with `--min-release-age=0` (documented in that file's own comment).
**`npm ci` is unaffected** — it installs what the lockfile pins, so CI is never blocked by the
freshness guard. planix sets `0` and was never affected.

## ⚠️ A `3.0.0-vue3.x` bump is not automatically mechanical

`.4`→`.5` is one commit — *"feat(CnAdminSettingsShell): the organisation credential broker's real
home (ADR-079 Step 2)"* — which **relocates a UI surface between components**: credential-broker
references go **22→15** in `CnAppRoot.vue` and **0→19** in `CnAdminSettingsShell.vue`
(`CnAppRoot` −120 net; a "−131" figure counts diff deletions, not net). An app rendering the
broker via `CnAppRoot` silently loses it. **Diff the two published tarballs' `gitHead`s before any
fleet-wide bump.**
