---
name: a-detail-page-widget-only-receives-the-props-the-component-declares
description: "CnDetailWidgetHost hands a widget only the content keys the component declares as props (pickDeclaredProps), so a dashboard-only alias like chartKind silently renders the default chart on a detail page."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

dossiq's LHS-matrix advice page (DqHandhaving) drew an empty area chart on 2026-10-19 although its cell source and highlight config were right.
- Cause: the detail page only passes content keys the widget declares as props. CnChartWidget declares `type`; `chartKind` is just the dashboard dispatcher's name for it, so `type` fell back to its default.
- Fix: set `content.type: "matrix"` (keep `chartKind` beside it with a widget note). A vitest (`detailChartsHaveType.spec.js`) now walks every detail page of both profiles and fails on a chart without `content.type`.
- A second, separate cause of the empty matrix: the stored recommendation had `matrixVersion: 2` while only matrix version 1 exists, so the cell filter found nothing (stale data, not config).
- Library item 83 (19 Oct 2026) makes detail pages accept `chartKind` as an alias; check the released version before relying on it. The library chart can draw the LHS matrix with a highlighted cell since 2.103, so no separate matrix widget was needed.
**Why:** a widget config that works on a dashboard page can render blank on a detail page with no error.
**How to apply:** when a widget draws its default on a detail page, check the library component's declared props first and use the prop name, not the dispatcher alias; list the cause as data separately if the filter value does not exist.

Related: [[a-measuring-stub-can-be-the-bug-you-chase]] [[pages-are-manifest-config-over-abstract-widgets]]
