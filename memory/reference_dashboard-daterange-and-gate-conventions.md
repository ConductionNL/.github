---
name: dashboard-daterange-and-gate-conventions
description: CnDashboardPage dateRange wiring recipe + Vue 2.7 inject-ref gotcha + gate-7 @no-admin-idor-exempt tag + gate-15 self-ref FP fixed
metadata:
  node_type: memory
  type: reference
  originSessionId: 531d7823-8803-4c8e-8f0c-da9d8c81a63a
  hub: hub_platform
  visibility: public
---

From the pipelinq Unified-Analytics decomposition (PR pipelinq#265 + hydra#36, 2026-06-12):

- **CnDashboardPage dateRange recipe**: manifest dashboard page `config.dateRange` = `{ enabled, showHeaderPicker?, persistKey, default: { preset }, presets: [{id,label,days}] }` — CnPageRenderer spreads `config.*` as props. Provide is `cnDashboardDateRange` (a ref of `{from,to,preset}`); widgets map preset→API param (pipelinq `rangeToPeriod()` in `src/services/analyticsPeriod.js`).
- **Per-widget date chips on CUSTOM widgets**: `layout[].dateChip: true` (nc-vue PR #5, schema 1.6.0) renders the shared-range chip in the widget title bar; combine with `showHeaderPicker: false` for chips-only. Chart widgets with `dataSource.bucket` get the chip automatically. Chips write the SHARED range. Chip popover presets are role=button (not menuitem) for Playwright.
- **Vue 2.7 inject-ref GOTCHA**: options-API `inject` of a setup-provided ref may arrive raw OR unwrapped — `this.x?.value` silently reads undefined when unwrapped (symptom: stuck defaults, watch never fires). Handle both shapes (`'value' in obj ? obj.value : obj`) or re-read via `inject()` in setup (CnChartWidget does the latter, with a comment explaining exactly this).
- **gate-7 exemption tag**: `@no-admin-idor-exempt <reason>` in the method docblock exempts deliberately app-wide endpoints (read-only proxies, availability probes, no caller-supplied object ids). Reason REQUIRED on the same line; mirrors gate-16/19 excludes. First consumer: pipelinq XWikiController.
- **gate-15 FP fixed**: detector counted a page's own `component:` field as "referenced as widget" → every custom page rendering CnDashboardPage self-flagged. Fixed in hydra#36.
- **CnStatsBlock**: zero count shows "No items found" unless `show-zero-count` or a `#value` slot — for volume KPIs pass `show-zero-count`.
- **npm cwd footgun**: Bash cwd persists across calls; `npm run build` from `openregister/custom_apps` walked up and built openregister. Always `cd` explicitly in build commands.
- Dev-env: `forms` app now installed in custom_apps (pipelinq manifest dependency); app store is disabled in config + custom_apps not www-data-writable → install apps by extracting the release tarball into `apps-extra/openregister/custom_apps/` on the host, then `occ app:enable`. Enabling apps can flip needsDbUpgrade → 503s; run `occ upgrade`.
