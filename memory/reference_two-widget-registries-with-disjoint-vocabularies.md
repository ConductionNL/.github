---
name: two-widget-registries-with-disjoint-vocabularies
description: "nc-vue resolved widgets against two registries on three surfaces with three different orders — the same widget key silently became a different component, or none, depending on which page component rendered it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T10:44:49.253Z
  hub: hub_platform
  visibility: public
---

`CnWidgetGrid` resolved a manifest `widgetKey` against `BUILT_IN_WIDGETS`;
`CnDetailPage` / `CnDashboardPage` resolved a widget def's `type` against the
**dashboard catalog**. Two registries, three surfaces, three different orders.

⚠️ **CORRECTION to the first version of this note.** The two vocabularies look
near-disjoint in the SOURCE, but the catalog is populated by SELF-REGISTRATION —
importing `CnWidgetGrid/registerDashboardWidgets.js` for side effects. Once that
import runs (hrmq does it explicitly), the catalog carries nearly everything:

```
type          catalog  builtin        type          catalog  builtin
chart           yes      no           stat            yes      no
object-table    yes      yes          object-list     yes      no
banner          yes      yes          stats-block     yes      no
data            yes      yes          files           yes      no
audit-trail     yes      yes          integration     NO       yes
related         yes      yes          metadata        NO       yes
```

🔑 **So the dangerous half was never the missing key — it was the ORDER.**
`chart` and `stat` are in BOTH. `CnDashboardPage` read the catalog ALONE, so an
app registering its own component under a name the catalog also has (hrmq
registers `TrendChartWidget` as `chart`) got **the library's component instead**.
It still rendered — just the wrong one, which is far harder to notice than a
blank. REQ-MVR-005 mandates custom-over-built-in.

Fixed in #709 (CnWidgetGrid + CnDetailPage) and #712 (CnDashboardPage — #709
missed the third surface). All three now read
**consumer registry → catalog → built-ins**, with `utils/widgetTypeAliases.js`
canonicalising `table`/`object-table` and `map`/`map-viewer`. No manifest
changes — both spellings stay valid, because a manifest is data an app shipped.

🔴 **`integration` must be EXCLUDED from that fallback.** It has its own branch
on both page components, and a def with no `integrationId` must fall through to
`unavailableLabel`. Letting it reach `BUILT_IN_WIDGETS.integration` rendered a
widget where the page means to say "unavailable" — the existing suite caught it.

Related: [[a-body-widget-short-circuits-the-typed-page-component]],
[[a-gate-that-supplies-the-condition-it-tests]], [[patterns]].
