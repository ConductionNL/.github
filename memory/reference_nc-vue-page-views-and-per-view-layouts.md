---
name: nc-vue-page-views-and-per-view-layouts
description: "nc-vue page views (2.67+): dashboard and detail pages take config.views with a switch, ?view= in the URL, per-user layout per view under dashboard-layout.<page>.view.<view>; the Edit button only appears with config.allowEdit, and view widgets are invisible to code that only reads config.widgets"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Built October 2026 for Ruben's "switch that swaps a container holding the grid" (H1), used first on dossiq's landing page (My work / My team):
- `config.views: [{ id, label, widgets, layout, icon?, emptyText? }]`, `config.defaultView`, `config.viewsLabel` on `type: dashboard` and `type: detail` pages (#1344). The switch is a named radio group with `aria-controls`; a greeting header widget whose options carry `view` (not `route`) draws it. On a detail page, views replace the automatic Data/Related body.
- Choice order: `?view=<id>` in the URL, then the stored choice (per page id), then `defaultView`, then the first view. An empty view shows `emptyText`, never a blank area.
- Per-view user layouts (#1359, 2.69): with `config.userLayout: true` each view saves under `dashboard-layout.<page>.view.<view>`. **The Edit button only shows with `config.allowEdit`**; five dossiq dashboards had userLayout on and no way to edit (dossiq #3330 added a test that every userLayout page has allowEdit).
- Code that walks `config.widgets` misses widgets moved into views: dossiq's `WidgetRoles::definitionsOn()` stopped enforcing widget roles after the move (fixed in #3414).
- Custom page `config` keys reach the component as attributes on its root element, so keep notes in the page `_note`, not inside `config`.

Related: [[nc-vue-setup-wizard-manifest-contract]]
