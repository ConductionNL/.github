---
name: ncvue-dashboard-empty-state-vs-bodywidgets
description: "CnDashboardPage showed \"No widgets configured\" AND rendered bodyWidget content at once — empty-state ignored hasBodyWidgets"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1b4e5f53-7e03-4596-aaad-102fec13aaa9
  hub: hub_ui-layer-traps
  visibility: public
---

`CnDashboardPage` (nc-vue) rendered its declarative bodyWidget sections
(`placement: before-grid/after-grid/end`, e.g. a `kind:'section'` chart component)
**and** the "No widgets configured" empty state simultaneously when a page had
bodyWidgets but no grid `widgets`/`layout`. Cause: the empty state used
`v-else-if="!hasWidgets"` (line ~196) and `hasWidgets` only checks
`layout.length || widgetRefItems.length` — it ignores `hasBodyWidgets`.

Fix: `v-else-if="!hasWidgets && !hasBodyWidgets"`. An empty grid `layout` then
renders an invisible gridstack container while the before-grid section shows
above it. Regression test in `CnDashboardPageBodyWidgets.spec.js`.

Symptom seen on pipelinq `#/rapportage`, `/rapportage/channels`, `/rapportage/agents`
— all three are `type:dashboard` pages with a single `bodyWidgets` section and no
grid widgets (LeadAnalyticsSection / ChannelDistributionSection / AgentPerformanceSection).
Fleet scan (manifest dashboard pages with bodyWidgets and no widgets/layout):
ONLY pipelinq's three rapportage pages were affected; one nc-vue fix covered all.
Remember nc-vue fixes need every consumer rebuilt ([[ncvue-fix-needs-every-consumer-rebuilt]]);
pipelinq builds against published dist (`useLocalLib=false`), so sync `dist/` into
`node_modules/@conduction/nextcloud-vue/dist/` then `npm run build`, and hard-bust
the immutable JS cache ([[nc-immutable-cache-bust]]).
