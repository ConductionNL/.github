---
name: declarative-report-widgets-over-openregister
description: A starter report is a manifest change, not code — type:dashboard stat/chart/object-table widgets read OpenRegister directly; four contract details bite.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

A `type: "dashboard"` page can be built **entirely in the manifest** over an
app's own register. No per-app Vue component, no per-app controller — the same
"provided by OpenRegister" shape as the Store. Used for the ADR-114 starter
reports in planninq, larpinq, filinq, decidiq, buildiq, opencatalogi, humaniq,
launchpad.

`config.widgets[]` + a parallel `config.layout[]` keyed by `widgetId`
(`gridX + gridWidth <= 12`). Three widget types:

- `type: "stat"` — `content.source = {register, schema, metric, field?, filter?}`
- `type: "chart"` — `content.dataSource.aggregate = {groupBy, metric, sumField?, topN?, otherBucket?, labelResolve?}`
- `type: "object-table"` — `content = {register, schema, filter, sort, limit, columns, viewAllRoute, …}`

**Four things that silently produce a wrong or empty answer:**

1. 🔴 **`sumField` vs `field`.** The chart aggregate names its numeric field
   **`sumField`**; the stat widget's `source` calls the same thing **`field`**.
   One word apart, and the wrong one renders an empty chart with no error.
   Metrics are `COUNT|SUM|AVG|MIN|MAX`; non-count needs the field.
2. 🔴 **Only scalar-equality filters work.** OpenRegister's aggregation endpoint
   evaluates nothing else. A multi-value or relative-date filter is *accepted
   and then not applied* — that is how decidiq's KPI cards came to show wrong
   numbers, and why they were rewritten as custom self-fetching widgets. It also
   folds neither **case** (filinq: `COMPLETED` vs `completed`) nor **language**
   (humaniq: `gemeld` vs `submitted` in the same app).
3. 🔴 **The schema slug is not the seed key** → [[the-schema-slug-is-not-the-seed-key]].
4. 🔴 **`viewAllRoute.name` must be a MENU route id**, not a page id. humaniq's
   pages are `LeaveRequestDetail` but the entries are `LeaveRequests` /
   `SickLeaveCases`. Verify against the effective manifest.

`groupBy` works on an **array** property with `labelResolve: {schema, labelField}`
— that is how "what do characters actually carry" is answered.

Build the effective manifest with `assembleFromDir()` from
`hydra-gates/scripts/lib/build_effective_manifest.js`.
