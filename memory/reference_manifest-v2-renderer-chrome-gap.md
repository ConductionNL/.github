---
name: manifest-v2-renderer-chrome-gap
description: "nc-vue v2 manifest body-widgets path renders a bare CnWidgetGrid (no page title/padding, 4px gap) in beta.111 AND local lib — petstore bridge-widget recipe + deploy/cache gotchas"
metadata:
  node_type: memory
  type: reference
  originSessionId: 959611e3-074d-4242-a898-a33264dceec5
  hub: hub_platform
  visibility: public
---

2026-06-12, verified on petstore: when a v2-manifest page declares `widgets[]` targeting the `body` slot, `CnPageRenderer` mounts a bare `CnWidgetGrid` (display:grid, gap 4px, 0 padding) and SKIPS the typed page component — so no page header, no padding, no nav-toggle clearance. Present in published `@conduction/nextcloud-vue` **1.0.0-beta.111** and the local lib alike (v2 pipeline commit 305b9c61, May 19). Proper fix belongs in the lib (render page chrome around the body grid) — candidate for next beta; the `cn-dashboard-widget-refinements` openspec in local nc-vue may cover it.

🔥 **STILL PRESENT at beta.213** (re-verified 2026-07-16 on hermiq's dashboard, live DOM): `hasDashboardPage:false, hasDashboardHeader:false, hasPageHeader:false`; `.cn-page-renderer`'s only child is `.cn-widget-grid`. **This — NOT a stale nc-vue version — is why a v2 dashboard's "margin looks off":** the first widget's own `<h2>` lands at x≈309, underneath the NC nav toggle (leftmost ~44px of `.app-content`). Don't chase a version bump for it.

**The library's contract** (`CnPageRenderer.vue` style comment ~line 1369): toggle-clearance padding lives PER-COMPONENT on each page's **HEADER** — `.cn-dashboard-page__header` carries `padding-inline-start: 56px` (44px toggle + 12px), and *"Only the HEADER shifts right — body widgets keep full width"* (so body widgets sitting flush IS intended). Two abstract fixes were already **rejected**: `.cn-page-renderer > *` (PR #355 — lost to scoped-style specificity + shorthand overrides) and a `.cn-page-renderer__viewport` wrapper (PR #359 — narrowed body content). **Do NOT "fix" this by padding `.cn-page-renderer`** — tried twice, reverted twice. Comment says *"Custom pages MUST add `padding-inline-start: 56px` to their HEADER element"* (docs/getting-started.md); a v2 page emits no header, so nothing carries it. Real fix = lib renders chrome (cf. ncvue#222).

**Established app-side remedy (hermiq, applied ~5× by 2026-07-16):** for a
`type:custom` page OR a below-header widget on a `type:index` page, the page's own
top heading collides with the toggle. Fix = `padding-inline-start: 56px` on that
FIRST heading only (dashboard-header rule). For a widget with several same-class
subheads, scope it: `.widget__section:first-of-type .widget__subhead { padding-inline-start: 56px }`
so only the topmost shifts and body/later sections keep full width. Pure
`type:index` pages (just the CnIndexPage toolbar, no big title) need NO fix.
🔥 `getBoundingClientRect().left` on the heading does NOT reflect the fix (padding
moves text inside a fixed box) — measure the TEXT via a `document.createRange();
range.selectNodeContents(h)` rect instead.

**App-side recipe (works on the npm beta; petstore is the reference):**
- Bridge widgets in `src/widgets/` registered in `src/registry.js` (kind:'widget'): `page-header` → CnPageHeader; `stats-block` → CnStatsBlock + OR count fetch (supports `filters` prop, e.g. `{status:"available"}`); `chart-by-field` → groups objects by a field, feeds CnChartWidget series/labels DIRECTLY (avoid its `dataSource`/useDataSource — broken ≤beta.111); `recent-objects` → CnDataTable rows fetch (`_order[@self.created]=DESC` works on OR API). Built-ins (object-table, card-grid) are presentational pass-throughs — they do NOT self-fetch rows.
- CnChartWidget hard-imports `vue-apexcharts` → app must install `apexcharts` + `vue-apexcharts@^1.7.0` (Vue 2) or the build fails.
- Interim padding lives in petstore `src/assets/app.css` on `.cn-page-renderer > .cn-widget-grid[data-slot='body']` (gap needs `!important` — inline style). Remove when the lib ships chrome.
- Header icons: `registerIcons({ Paw })` in main.js — CnIcon falls back to HelpCircleOutline ("?") for unregistered names.

**Petstore dev-loop gotchas:** served copy = `apps-extra/openregister/custom_apps/petstore/` (whole custom_apps bind-mounted); deploy = `rsync -a --delete js/ ../openregister/custom_apps/petstore/js/` (chown 1000:1000 via container root first if www-data). Petstore script URLs have NO `?v=` cache-buster → browser serves stale bundles silently; force with `fetch(src,{cache:'reload'})` + reload. `NC_VUE_LOCAL=0 npm run build` forces the npm package over the `../nextcloud-vue` alias (env override added to webpack.config.js this session). The stats-block widget originally lived only on petstore branch `deliver/widgets-metrics-and-tests-20260612` (ad6eb73).

Related: [[app-served-paths]], [[dev-container-topology]]
