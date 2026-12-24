# ADR-061: Frontend Bundle and Boot Hygiene

## Status
Proposed

## Date
2026-07-07

## Context

The bundle half of the 2026-07-07 performance sweep confirmed the fleet ships
avoidable weight into every app, with one shared-library root cause and several
per-app amplifiers.

**Root cause — nc-vue defeats tree-shaking.**
`@conduction/nextcloud-vue` (`package.json`) declares `"sideEffects": true` and
exposes a single monolithic barrel entry (`src/index.js` — `export *` plus
~100+ named `Cn*` exports). With side-effects declared, bundlers cannot drop
unused exports, so every consuming app's main chunk unconditionally ships
ApexCharts, GridStack, DOMPurify, focus-trap, ajv, etc. — regardless of which
components it uses. The 2026-07-06 manifest audit already measured ~340KB of
dead manifest-validator alone in every bundle. This is the single highest-
leverage frontend fix and is only fixable in the library.

**Amplifier 1 — the manifest is shipped huge and re-merged reactively.**
shillinq bundles a **1.01MB** manifest (434KB base + 74 fragments via
`require.context`) into one chunk and re-merges it on every boot; procest ~130KB;
hrmq re-reads/re-decodes `manifest.json` from disk on every `manifest()` HTTP
call with no `Cache-Control`/`ETag`. No app passes the manifest to Vue as a
frozen/`markRaw` object, so Vue 2 deep-reactive-converts a large static JSON blob
on every boot. `buildManifest`/`mergePages` in nc-vue does an O(n²) `findIndex`
per fragment with no memoization or build-time pre-merge.

**Amplifier 2 — dead and duplicated dependencies.**
`devtool: 'source-map'` in production `webpack.config.js` ships full source maps
(~77MB of `.map` files) from ~17 apps (only pipelinq and openregister have
fixed it). Dead deps recur: openconnector `apexcharts`+`vue-apexcharts`+
fortawesome (zero imports), softwarecatalog `apexcharts@3` (nc-vue ships v4),
openbuild `bootstrap-vue` (zero imports), lodash full-barrel imports for one
function in opencatalogi/openconnector/softwarecatalog. Several apps hand-roll
`vue-apexcharts` (larpingapp `SkillUsageChart`) instead of using nc-vue's
`CnChartWidget`.

## Decision

### 1. nc-vue becomes tree-shakeable
`@conduction/nextcloud-vue` MUST set `"sideEffects": false` (with an explicit
allowlist for any genuine side-effecting CSS/polyfill imports) and provide
per-component ESM subpath exports so consumers pull only what they import. This
is the platform fix; per-app bundles shrink without any per-app change.

### 2. Manifest is loaded cheaply and mounted non-reactively
- The effective manifest MUST be passed to Vue as a frozen / `markRaw` /
  `shallowRef` object — it is static config, never mutated at runtime (nc-vue's
  editor-mode is the one exception and opts in explicitly).
- `buildManifest`/`mergePages` MUST memoize its index and avoid O(n²) per-
  fragment scans; large fragment sets are pre-merged at build time or lazy-
  loaded per route rather than shipped and merged whole on boot.
- The manifest HTTP endpoint MUST send `Cache-Control`/`ETag` and not re-decode
  from disk per request.

### 3. Production builds ship no source maps; no dead deps
- Production `webpack.config.js` MUST NOT use `devtool: 'source-map'` (use
  `false` or a hidden/nosources variant) — pipelinq/openregister are the
  reference.
- Shared heavy deps (`apexcharts`) come from nc-vue, never re-declared per app;
  `fortawesome` stays app-local (per existing fleet rule). Charts use nc-vue
  `CnChartWidget`, not hand-rolled `vue-apexcharts`.
- lodash is imported per-function (`lodash/cloneDeep`) or via a tree-shaking
  plugin, never the full barrel.

### Enforcement
- New hydra gate `frontend-bundle-hygiene`: fail on `devtool: 'source-map'` in a
  production webpack config; on a dependency declared in `package.json` with zero
  `import`/`require` in `src/`; on a full-barrel `import _ from 'lodash'`; and on
  a direct `vue-apexcharts` import when `CnChartWidget` is available. Diff-scoped
  per ADR-020.
- A `depcheck` step in CI catches dead deps generally.

## Consequences

- The library fix (Decision 1) is authored as nc-vue change
  `bundle-tree-shaking-and-code-splitting`; the manifest-reactivity fix as
  `manifest-shallow-reactivity-by-default` (both written this sweep). These two
  land the fleet-wide wins; the per-app changes are cleanup on top.
- Per-app remediation changes already written this sweep: openbuild
  `openbuild-prod-build-bundle-hygiene`, openconnector
  `frontend-bundle-dead-deps-cleanup`, softwarecatalog
  `bundle-hygiene-apexcharts-lodash`, opencatalogi `tree-shake-lodash-cherry-picks`,
  larpingapp `larpingapp-chart-widget-via-ncvue`, shillinq
  `shillinq-manifest-boot-payload-reduction`, procest
  `performance-hardening-audit-log-and-boot`, hrmq `hrmq-manifest-boot-and-http-cost`,
  zaakafhandelapp `optimize-klanten-search-and-bundle-trim`.
- Decision 1 changes nc-vue's public packaging; it needs a careful pass that no
  consumer relies on a side-effecting import, and a coordinated beta publish.
