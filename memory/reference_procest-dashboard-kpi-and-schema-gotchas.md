---
name: procest-dashboard-kpi-and-schema-gotchas
description: "V2 manifest widgets[] bypasses CnDashboardPage (no header/title/actionsComponent) — pipelinq-style KPI dashboards need config.widgets+layout+slots; procest case schema stores statusHistory/activity/geometry as JSON-encoded STRINGS"
metadata:
  node_type: memory
  type: reference
  originSessionId: ad5e67a7-2fec-4169-9208-11ff6afcdcc2
  hub: hub_platform
  visibility: public
---

Two gotchas from the procest dashboard rebuild (2026-06-12, branch `fix/casedetail-sidebar-strip`, uncommitted):

**1. V2 manifest `widgets[]` bypasses CnDashboardPage.** When a `type:"dashboard"` page has top-level `widgets[]` entries with `slot:"body"`, CnPageRenderer renders a bare CnWidgetGrid — NO page header, NO title, NO `actionsComponent`. For the pipelinq-style dashboard (title + "+ New X" buttons + KPI cards) you must use the typed path: `config.widgets` + `config.layout` (GridStack) + page-level `slots: {"widget-<id>": "<registryKey>"}` + `actionsComponent`. KPI cards = small self-fetching `CnStatsBlock` widgets; share data via a cached-promise `dashboardData.js` service + `dashboardRefreshMixin` (pipelinq pattern, now also in procest). Registry `kind:"widget"` entries need `defaultSize/minSize/maxSize/allowedSlots/propsSchema` metadata or CnAppRoot warns per field.

**2. procest case schema: `statusHistory`/`activity`/`geometry` are JSON-encoded STRINGS** (per `lib/Settings/procest_register.json`), not arrays/objects. OR rejects raw arrays with 400 "should be type 'string or null'". Frontend writers must `JSON.stringify()` (fixed in CaseCreateDialog, QuickStatusDropdown, DeelzaakCreateModal); readers use `parseJsonArray()` from `src/utils/caseHelpers.js`.

**3. Index-page "View" is dead by default in manifest apps.** CnIndexPage's built-in View action only emits a `view` event that CnPageRenderer never handles — so manifest `type:"index"` pages need `"showViewAction": false` + an explicit row action `{"id":"view","label":"View","icon":"icon-info","handler":"navigate","route":"<DetailPageId>","type":"handler"}` (navigates with `params:{id: row[rowKey]}`). Pipelinq already did this per-page; procest now has it on all 22 index pages. Plain-string entries in `actions` (e.g. `"view"`, `"create"`) are scaffold debris and do nothing.

**4. `CnEmptyState` does NOT exist in @conduction/nextcloud-vue** — importing it resolves to `undefined` and Vue silently renders a dead `<cnemptystate>` tag (no error, no empty state). Procest had 6 components with this (AdviesPanel, Leges panels, the new tabs) — all swapped to `NcEmptyContent` (`:title` + `:description`). Grep other apps for `CnEmptyState` before trusting their empty states.

**5. procest-case-relation-tabs is DONE (2026-06-12).** The Tasks/Decisions/Documents case-sidebar stubs ("being migrated…") are now real: self-fetching lists over `task`/`decision`/`caseDocument` filtered by `_filters[case]`, CRUD via lib `CnFormDialog` (manual `fields` + static `enum`/`enumLabels` for decisionType) + `CnDeleteDialog` (two-phase `setResult` pattern), Tasks navigates to TaskNew/TaskDetail. Tab components receive `objectId` via CnObjectSidebar `sharedTabProps` (NOT `caseId` — AdviesPanel's required `caseId` prop is never passed and its fetch silently no-ops; latent). `caseDocument` type now registered in store.js (slug fallback). DocumentChecklist remains orphaned + schema-drifted (matches `cd.documentType` which the caseDocument schema lacks).

Also fixed same session: procest `/` 404 = duplicate route name `dashboard#page` (SPA catch-all overwrote the root route; fix = `'postfix' => 'catchall'`); deep-link race = components must `await initializeStores()` in mounted() before objectStore fetches; CaseEmailTab OR URL missed register segment; nc-vue CnObjectMetadataWidget metadataSource now null-guards objectData. Related: [[or-app-register-config-and-magic-tables]], [[procest-or-saveobject-drift]].
