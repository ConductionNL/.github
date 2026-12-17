---
name: openregister-ne-filter-drops-null-rows-use-ornull
description: "A SQL `ne`/`notIn` filter on a magic table drops NULL rows; OpenRegister PR #4697 adds an `orNull` modifier in the operator bag, which the aggregation endpoint ignores."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Operators today: `=`, list (IN), gte/lte/gt/lt, in, notIn, ne, isnull, like, plus IS NULL / IS NOT NULL sentinels; all operators in one bag are ANDed.
- `?isFinalStatus[ne]=true&isFinalStatus[orNull]=true` (or `_ne`/`_orNull` suffix) means "not true or not set"; PHP `['isFinalStatus'=>['ne'=>true,'orNull'=>true]]`; nested paths work too (`dwell.breached[...]`). Implemented in `NullFilter::conditionsFor()` for the six builders (QueryBuilder and raw UNION SQL paths).
- Not covered: `AggregationRunner` silently ignores unknown operators, so widgets counted through aggregations do not get `orNull`; the facet path reads an operator bag as a plain value list.
- Changing `ne` to IS DISTINCT FROM semantics was proposed and rejected as a separate announced change (it would change counts for every caller).
- Same lane (#4699): the table write step read `schema_version` but the entity serialises `schemaVersion`, so `_schema_version` was written NULL on every save (no writer sets it yet, so latent).
- Existing `ne` semantics were kept on purpose (changing them shifts counts in every app); because the aggregation endpoint ignores `orNull`, dossiq's dashboard widgets (20-21 Oct 2026) took their counts from list totals.
**Why:** "not final" lists silently excluded rows with no value.
**How to apply:** use `orNull` for "false or unset" filters; check whether the consumer goes through search or aggregation.
