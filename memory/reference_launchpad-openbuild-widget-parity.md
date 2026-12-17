---
name: launchpad-openbuild-widget-parity
description: "LaunchPad keeps its OWN widget registry (constants/widgetRegistry.js); OpenBuild lists nc-vue's dashboardWidgetRegistry — parity = add entries to LaunchPad's, importing nc-vue renderers/forms"
metadata:
  node_type: memory
  type: reference
  originSessionId: f3a1fe63-be5a-4305-b0f1-e8e204a3bca0
  hub: hub_platform
  visibility: public
---

OpenBuild's add-widget modal enumerates nc-vue's **`dashboardWidgetRegistry`** (every `Cn*Widget/index.js` self-registers via `registerDashboardWidgets.js`). **LaunchPad keeps its OWN hardcoded registry** at `launchpad/src/constants/widgetRegistry.js` (`{ renderer, form, defaultContent, displayName, icon }` per type), so it can lag OpenBuild. To add a widget to LaunchPad: import the nc-vue renderer+form from the barrel and add a registry entry + add the type key to `EXPECTED_TYPES` in `widgetRegistry.completeness.spec.js` (REQ-WDG-023 drift guard) + add the components to the test stub `tests/vitest/stubs/conduction-nextcloud-vue.js` (else `entry.form` is undefined and the completeness test fails).

**2026-06-23 — added 7 OpenBuild analytics widgets to LaunchPad** (dev `06afbc12`; nc-vue beta PR Conduction/nextcloud-vue#32):
- Type keys + nc-vue components: `stat`=CnStatWidget (KPI), `delta`=CnDeltaWidget, `gauge`=CnGaugeWidget, `object-list`+`table`=CnObjectListWidget, `stats-block`=CnStatsBlockWidget (Statistic card), `chart`=CnChartWidget. Forms: Cn{Stat,Delta,Gauge,ObjectList,Chart,StatsBlock}WidgetForm.
- **They were NOT in the nc-vue barrel** (`src/index.js` / `src/components/index.js`) — only CnChartWidget + CnStatsBlockWidget were. PR#32 exports the 4 missing renderers + 6 forms (each form needed a new `index.js`) and adds a `docs/components/cn-*.md` per export (check:docs gate: file-per-export; a comment INSIDE the `export {}` block in src/index.js breaks its parser — keep comments out of that block).
- **All OR-data-driven**: each renderer self-fetches its OR aggregate at runtime via `generateUrl` (no build-time OR dep — consistent with [[mydash-no-or-dependency]], the BI-reads-OR-live pattern); forms self-fetch schema props via `fetchSchemaProperties`. Register/Schema are free-text slug inputs (placeholders are examples, e.g. pipelinq/lead).
- **`stat`/`delta`/`gauge`/`object-list`/`table` are drop-in** (accept a `content` prop). **`chart`/`stats-block` are NOT** — CnChartWidget is a pure apexcharts wrapper (props `type`/`series`/`dataSource`), CnStatsBlockWidget takes `dataSource`/`title`/`countLabel` as separate props. LaunchPad wraps them in thin hosts `ChartHost.vue`/`StatsBlockHost.vue` (in `components/Widgets/Renderers/`) that map the registry `content` shape → the underlying props (mirrors CnDashboardPage's `getChartProps`/`getStatsBlockProps`). Both underlying components self-fetch via `useDataSource`.
- LaunchPad dep `@conduction/nextcloud-vue ^1.0.0-beta.101` auto-accepts the new beta once PR#32 merges+releases — no manual bump.
- UI-verified live: stat=58, gauge 58/100, delta 58/0%, object-list/table=real lead rows, stats-block "Objects 58", chart=apexcharts canvas.

Related: [[launchpad-app-id]] · [[launchpad-mydash-deploy-mismatch]]
