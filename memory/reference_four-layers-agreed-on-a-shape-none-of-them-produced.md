---
name: four-layers-agreed-on-a-shape-none-of-them-produced
description: "shillinq's budget-line page rendered \"No budget lines\" over live data because the declaration, the placeholder, the normaliser and the drilldown filter were each written against an imagined API — every one failing silently with HTTP 200."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-25T21:42:36.366Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

shillinq#1216, closed 2026-08-25. `committedVsRealisedPerBudgetLine` returned
`groups: []` against four live `CommitmentLine` objects. **Four independent
layers were wrong, and not one of them raised, logged or returned 4xx.**

1. **The declaration spoke a grammar the engine does not read.** It used
   `source` and a `sum` list. OpenRegister's annotation keys are
   `field / filter / from / groupBy / join / metric / metrics / select / where`.
   The runner matched the aggregation BY NAME and understood none of its body →
   `metric:""`, `field:null`, `groups:[]`.
2. **The scoping filter named a placeholder that does not exist.**
   `"@self.administrationId"` — `PlaceholderResolver` implements `$currentUser`
   and nothing else, and leaves an unknown placeholder LITERAL. So the filter
   became `administrationId = '@self.administrationId'` and matched every row
   away.
3. **The normaliser read `payload.buckets` holding flat rows.** No version of
   the engine emits that; it returns `groups[].{keys,values,joined}`. It
   returned `[]` regardless of the data.
4. 🔑 **The drilldown filtered on COLUMN names, wrapped in `filters[...]`.**
   OpenRegister matches on the **property** name and reads **bare** params.
   Measured: `?programme=5.1&costCentre=FAC-2026` → 6 rows;
   `?programme=5.1&cost_centre=FAC-2026` → **0 rows, HTTP 200**. A filter on a
   property that does not exist is not an error — it is an empty set. Sibling
   of [[a-bare-control-param-is-a-property-filter]]: shard tables snake_case
   properties into COLUMNS, but the API speaks PROPERTIES.

🔴🔥 **Every failure produced an empty set, which reads exactly like "no data
yet".** The page's own empty state was the disguise.

🔴 **The tests were part of it.** `CommitmentAccountingFragmentTest` asserted
`source` and `sum` — it compared the declaration to ITSELF, so it passed
throughout and would have forever. And the e2e drilldown test
`test.skip(!opened, 'no CommitmentLine seeded')` **skipped itself** on exactly
the symptom, so the suite could never go red. See
[[a-stand-down-is-where-defects-hide]].

🔑 **Only running it against a real instance found any of this.** Every unit
test, validator and gate was green the whole time. The fix needed three
OpenRegister PRs (composite `groupBy` in the validator + `join` #2846,
annotation `metrics` #2849, caller-supplied NARROWING filters #2852) before the
declaration could even be expressed.

⚠️ **A declared aggregation cannot name a per-caller value.** Scoping must come
from the caller — and openregister#2852 makes that safe by refusing any request
filter that would relax a declared key, so it can narrow but never widen.
