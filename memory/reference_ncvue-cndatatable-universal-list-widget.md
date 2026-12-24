---
name: ncvue-cndatatable-universal-list-widget
description: CnDataTable is the universal list/table widget — hideHeader +
metadata:
  node_type: memory
  type: reference
  originSessionId: 3e874d4b-f99a-4ca3-8d69-a33b0018fca3
  hub: hub_platform
  visibility: public
---

`@conduction/nextcloud-vue` `CnDataTable` is the SINGLE universal table/list component. `CnTableWidget` is a deprecated shim over it; `CnObjectListWidget` is the heavier object-list variant. Prefer `CnDataTable` — do NOT hand-roll `<ul>` list widgets (scholiq's old `ManageListWidget`) or use `NcDashboardWidget` (procest's old signalling widgets) for dashboard lists.

Key props/slots for a compact "name + trailing status" dashboard list (the scholiq/procest look):
- `hideHeader` — drop the column-label `<thead>` (added 2026-07-05, beta ≥ beta.153).
- `#footer` scoped slot `{total, shown}` — render your own footer link (a "+ New" create action or an always-shown "View all") with your own click handler; works outside a vue-router context (the built-in `viewAllRoute` link uses `$router.push`, which no-ops on the native NC Dashboard). Falls back to the built-in link when no slot given.
- `:rows` (supplied) OR `register`+`schemaId`/`schema` (self-fetch); `:columns` accepts bare string keys or `{key,label,cellClass,width,...}`.
- Cell utilities in `table.css` (added same change): `cn-cell--strong` (bold name), `cn-cell--muted`, `cn-cell--end` (right-aligned) — set via a column's `cellClass`.
- `@row-click` event (row object) for same-tab nav via `window.location.href` (works in SPA history router AND native NC Dashboard); OR `rowClickRoute` prop for `$router.push` in SPA-only contexts.

Shipped 2026-07-05: nc-vue PR #85 → beta. procest 6 signalling widgets + scholiq ManageListWidget migrated to it. See [[ncvue-app-lib-resolution-and-beta-publish]] for how apps consume the beta build.
