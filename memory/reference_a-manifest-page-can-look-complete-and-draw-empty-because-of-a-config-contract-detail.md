---
name: a-manifest-page-can-look-complete-and-draw-empty-because-of-a-config-contract-detail
description: "Two dossiq pages drew empty or lost text because config values did not match the contract: a period preset id sent as the API's `period` param, and record-list rows reading their second line from `meta` while the widget declared `text` (feed layout only)."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

18 Oct 2026 (BLD-Dq-H, DqDoorlooptijd and DqProcesanalyse).
- The page sends the selected period preset's id as `period`; `/api/doorlooptijd/metrics` accepts only a month count like `12m`. The default preset id was `year`, so the endpoint answered 400 `period must look like 12m` and every KPI, chart and custom widget stayed empty. Fix: the preset id is `12m`; browsers that stored `year` under the persistKey depend on the library falling back to the default preset.
- `CnRecordListWidget` rows read their second line from `meta`; `text` is read only by the feed presentation, so "Mediaan N dagen, N keer" never showed.
**Why:** both pages passed lint, manifest and vitest and were found only by hitting the endpoint and reading the widget contract.
**How to apply:** for a page that draws empty, GET the endpoint it calls with the exact params the preset sends; check which widget key the chosen layout reads.
