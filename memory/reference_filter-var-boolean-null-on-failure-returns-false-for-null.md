---
name: filter-var-boolean-null-on-failure-returns-false-for-null
description: "PHP filter_var(null or '', FILTER_VALIDATE_BOOLEAN, FILTER_NULL_ON_FAILURE) returns false, not null, so a missing boolean parameter reads as an explicit no"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

20 Sep 2026, opencatalogi#1557: `ServiceCatalogueController::recordVerdict` passed a missing `helpful` straight to `filter_var`. An anonymous caller who sent no verdict had "not helpful" recorded, and the `missing-verdict` refusal was unreachable.

**How to apply:** check presence (`=== null || === ''`) before coercing; test the omitted parameter, not only invalid values like "maybe".
