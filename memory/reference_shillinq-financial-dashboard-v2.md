---
name: shillinq-financial-dashboard-v2
description: Financial-insight dashboard (PR
metadata:
  node_type: memory
  type: reference
  originSessionId: 3af3e189-b835-47ea-adcc-d3d9bd206aa2
  hub: hub_platform
  visibility: public
---

shillinq Financial overview v2 (PR #311, branch `feat/financial-dashboard-graphs`, OpenSpec `financial-dashboard-graphs`): count cards → KPI strip + margin(€/% toggle)/turnover/cashflow(+dimmed CashflowWeek forecast)/billable(hours/% toggle) charts + open AR/AP tables. Live-verified, 14 vitest + 7 Playwright green.

**Custom-widget recipe (fleet-reusable, v1 manifests):** dashboard page keeps `type:"dashboard"`; add `page.slots: { "widget-<id>": "RegistryName" }` → CnPageRenderer mounts the registry component (any kind; register `kind:"widget"`) into CnDashboardPage's `#widget-<id>` scoped slot, wrapped in CnWidgetWrapper. Component receives `{ item, widget }` props; per-widget config via `widget.props`. Widget def `type:"custom"`, layoutItem supports `showTitle:false`.

**Architecture:** pure series module (`financialSeries.js`) + module-scoped fetch-once composable (`useFinancialData.js`, one GET per schema via `/apps/openregister/api/objects/shillinq/<Schema>`). GLLine.transactionId matched against BOTH OR object id and transactionNumber; margin from Account.accountType; liquid assets = assets + `^10` number or bank/kas name.

**Seed:** `scripts/seed-demo-financials.py` (`--wipe` to reseed; DEMO- prefix + administrationId demo-administration). Gotchas: OR magic-table creation races on concurrent first-inserts per schema (pg_type dup) → serialize first object per schema; APTransaction requires `lines[{description,accountNumber,amount}]`; CashflowWeek requires horizonId + inflows_ar_geprognosticeerd + outflows_ap_geprognosticeerd; dev container drops/5xx-es bursty requests → retry w/ backoff, ≤4 workers.

**Gotchas fixed en route:** manifest pages referenced nonexistent schema `APInvoice` → real schema is `APTransaction`; shillinq package.json was missing webpack-vue-config peers (babel-loader, node-polyfill-webpack-plugin, ts-loader, webpack-dev-server) — any `npm install` pruned the hand-installed ones and broke the build (now saved); widget embed bundle used Vue 3 `createApp` on Vue 2.7 (runtime-broken, fixed). ApexCharts hides single-series legends — e2e toggle assertions must use aria-pressed + y-axis `%` labels, not legend text.

**Left in tree, NOT mine:** uncommitted `lib/Settings/register.d/bookkeeping-quote-order-invoice.json` mail-template change from a concurrent session. Gate-18 legacy notification dialect (7 rules) pre-existing, owned by [[fleet-notification-rollout]] shillinq change.
