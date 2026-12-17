---
name: detail-page-widget-resolution
description: "How manifest detail-page widgets resolve (two render paths), killing double-data/metadata-card, and the dev-env JS cache gotcha"
metadata:
  node_type: memory
  type: reference
  originSessionId: c75831c1-9c85-482e-906a-e9303eb26492
  hub: hub_platform
  visibility: public
---

Cleaning up "double Data widget + old Metadata card" on conduction detail pages (procest first; scholiq/zaakafhandelapp/opencatalogi have the same pattern). Reference model = petstore.

**Two DIFFERENT body-render paths** (nc-vue beta.139):
- `page.widgets[]` with `slot`/`widgetKey` → `CnPageRenderer` → `CnWidgetGrid`; resolves key via app `cnRegistry` → `BUILT_IN_WIDGETS` → catalog `getWidgetTypeEntry`. Spreads the detail object context as **props**.
- `config.widgets[]`+`config.layout` → `CnDetailPage` config-grid; resolves widget `type` via the **catalog only** (`getWidgetTypeEntry`), and provides object context via a `cnObjectContext` **inject** (`{objectId,register,schema}` strings).
- GOTCHA: `CnPageRenderer.resolvedProps` sets the `widgets` prop from `page.widgets` (top-level), which **shadows** `config.widgets`. Never put both on one page. Use `config.widgets` OR page-level `slot:body`, not both.

**Custom keys aren't built-ins.** `audit-trail`/`related-index`/`action` are NOT nc-vue built-ins in any version → "Unknown widgetKey" → render blank. Fix per-app (no nc-vue release needed):
- `object-list` (self-registers in the catalog via `CnObjectListWidget`) replaces `related-index`. Needs `CnDetailPage` for `@objectId` filter scoping (reads `cnObjectContext` inject); does NOT scope in the `CnWidgetGrid` slot path. Content: `{register,schema,filter:{fk:"@objectId"},sort,limit,columns:[{key,label}],rowRoute}`.
- `audit-trail` → a thin app adapter (`AuditTrailWidget.vue`) wrapping `CnAuditTrailCard` that resolves register/schema/objectId from EITHER the `cnObjectContext` inject (CnDetailPage) OR spread props (CnWidgetGrid). Register it BOTH in the app registry (`kind:'widget'`) AND the catalog (`registerDashboardWidget('audit-trail',{renderer})`) so it works in both paths.
- Metadata card is DEPRECATED as a permanent widget → drop it; metadata is on-demand via the Data widget's Actions ⋯ menu + `config.sidebar.showMetadata:true`. Field-group `data` tabs (props.config.fields) fold into the single Data widget (all fields shown); true body field-sections need nc-vue to forward `include/exclude` in the `type:'data'` branch (fast-follow, gated on nc-vue publish).

**Uniform model per detail page:** `config.widgets:[data, object-list(children), audit-trail]` + `config.layout` (12-wide stacked) + `config.sidebar:{enabled,showMetadata}`; remove page-level `widgets[]`. Keep CaseDetail's `config.sidebarTabs` (leaf component tabs) — coexists with config.widgets. procest applied 2026-07-03, commit `18a1d1d17` on branch `fix/dashboard-widget-routing-i18n-kpi`.

**Dev-env JS cache gotcha (cost hours):** NC serves `/custom_apps/*/js/*.js?v=<token>` with an immutable Cache-Control; the token is tied to the app **version**, not file content, so webpack rebuilds are NOT reflected in the browser. Reliable verify loop: `occ config:system:set debug --value true --type boolean` (disables immutable cache) AND use a fresh browser context (close/reopen). SPA deep links 404 on hard-nav in this env — navigate via the app root then `n.__vue__.$router.push('/route/:id')`. [[openbuild-deploy-path-and-cachebust]] [[test-through-ui-not-api]]
