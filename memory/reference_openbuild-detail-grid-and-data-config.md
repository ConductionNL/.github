---
name: openbuild-detail-grid-and-data-config
description: "OpenBuild detail page = adjustable GridStack body (Data+Related defaults), unified per-property data config across widget + edit modal, tabbed Related widget"
metadata:
  node_type: memory
  type: reference
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: hub_platform
  visibility: public
---

OpenBuild in-app detail-page editing, built in `@conduction/nextcloud-vue` on branch `feat/detail-grid-and-data-edit` → **PR #53 → beta** (2026-06-25). Integration line is beta, not development.

## Detail page is an adjustable grid
- `CnDetailPage` body is a real **GridStack** grid (`CnDashboardGrid`), seeded with **Data + Related** default widgets via shared `src/utils/defaultDetailGrid.js` (one source of truth, used by both the page and the edit button).
- **Eject-on-edit**: entering OpenBuild edit mode copies the defaults into `page.config.widgets`/`layout` (`ejectDetailGridIfNeeded` in CnOpenBuildEditButton). From then the grid is **manifest-backed** — drag/resize, per-property config and Add-widget all mutate the working manifest in place and persist on Save. No server/backend — same client manifest path dashboards use. The route-sentinel resolver is reference-preserving (ADR-041), so in-place edits flow through.
- **Add widget** on detail pages: `CnAddWidgetModal` gains a `surface` prop; CnOpenBuildEditButton passes `surface="detail-page"` so detail-only types (incl. a 2nd `data` widget) appear. `onAddWidgetSubmit` appends to `config.widgets`/`layout` for `type==='detail'` too.

## Per-property data config (one map, two surfaces)
- `fieldsFromSchema` (utils/schema.js) now honors `overrides[key].hidden` (filter) and `overrides[key].order` (sort wins over schema order) — the data widget AND the edit modal (`CnFormDialog`) render from ONE overrides map. The data widget dropped its bespoke hidden→exclude/re-sort.
- `CnObjectDataWidget` Edit action forwards `overrides`/`exclude`/`include` to `CnFormDialog`.
- Editor `CnObjectDataWidgetForm`: loads properties from the page's `cnObjectContext` (injected; CnAddWidgetModal re-provides the active page's `{register,schema}` as `dataContext` since the modal teleports out of the page tree). Drag-to-reorder rows, layout presets (Stacked/2-col/3-col), and `fetchSchemaProperties(..., {includeId:true})` so `id` is listable/hideable. register/schema are **inherited** (not required) on a detail page.

## Title / chrome
- Registry entries may declare `ownsTitle: true` (the `data` widget does) → CnAddWidgetModal hides its generic "Custom title" chrome so there's a single Title field.
- Grid `<h3>` section heading renders ONLY for consumer `#widget-<id>` slots (bare content); built-in widgets draw their own card header (no duplicate title). Gated by `showGridTitle(item)`.

## Related widget
- Adopted the **tabbed self-fetch** `CnRelatedObjectsWidget` (register/schema/id → `/relations` + `/uses` + `/used` + `/files`, one tab per non-empty group, count badges, per-leaf "open in sidebar"). `toLeafRow` label falls through title/cardTitle/displayName/summary/subject/question/roomName/basename/message so no leaf shows its numeric id.

Full nc-vue suite at adoption: 345 suites / 3617 tests. See [[nc-immutable-cache-bust]] (debug=false now re-enables ?v=) and [[universal-in-app-editing-adr041-2026-06-18]].
