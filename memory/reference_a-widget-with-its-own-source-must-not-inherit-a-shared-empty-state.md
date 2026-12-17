---
name: a-widget-with-its-own-source-must-not-inherit-a-shared-empty-state
description: A dashboard widget reading its own collection renders empty forever if it inherits an emptyState computed from the shared daily rollup
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

portaliq's `trafficWidgetMixin.emptyState()` answers `'no-data'` when
`!summary.hasData`, i.e. when the DAILY ROLLUP is empty. That is right for every
widget reading `summary` — and wrong for the one reading its own collection.

`TrafficRecordings` loads `portalTrafficRecording` directly. A recording is
stored the moment a visit ends; the rollups are written by an aggregation job
the widget's own empty state describes as arriving "within fifteen minutes of the
first visit". So on every fresh portal and every CI run, recordings existed and
the operator was told "No traffic recorded yet".

It also made two branches unreachable exactly when they were needed:
`traffic-recordings-off` and `traffic-recordings-empty` both render only when
`emptyState === ''`.

**Why:** portaliq's `traffic-experiments` e2e failed on every push after #449.
The test proved the recording existed through the API, then found no row.

**How to apply:** before reusing a shared `emptyState`, ask what SOURCE the
widget reads. Override only the branch that differs, and keep `'not-measured'` —
that one is true whatever the rollups say. The check that distinguishes them:
does the widget's data come from `summary`, or from its own `fetchCollection`?

Related: [[a-component-read-through-the-object-store-needs-its-type-registered]].
