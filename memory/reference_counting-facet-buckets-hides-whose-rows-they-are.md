---
name: counting-facet-buckets-hides-whose-rows-they-are
description: "A federated search returned 3 facet buckets and they were the LOCAL buckets — counting them said \"works\", comparing them said \"covers the wrong corpus\""
metadata:
  node_type: memory
  type: reference
  originSessionId: 51d38a8e-4c1b-41a0-8de0-911b56dfa310
  modified: 2026-08-20T09:24:44.293Z
  hub: hub_ci-probe-design
  visibility: public
---

OpenCatalogi's `/api/federation/publications` aggregates federated results.
Measured 2026-08-20 on the two-instance demo rig:

```
_aggregate=false    4 results   bestuur=2, openbaarheid=1, financien=1
(federated)        11 results   bestuur=2, openbaarheid=1, financien=1
```

**Identical buckets, different totals.** Facets are computed over LOCAL rows
only. Seven federated publications carrying `vergunningen`, `ruimte`,
`verkeer` appeared in no bucket, so a visitor filtering by theme filters a
corpus that is not the one they are searching.

I got this wrong TWICE before getting it right, and both wrong answers came
from the same habit:

1. First rig: 0 buckets → "facets are dropped when federated". Actually that
   rig's own local rows carried no themes. The defect was wearing a zero.
2. After seeding local themed rows: 3 buckets → "facets survive aggregation,
   the defect is fixed". The buckets were local-only the whole time.

🔑 **A COUNT ANSWERS "HOW MANY", NEVER "WHOSE".** A facet count is satisfied
by any rows at all, so it reports success on precisely the corpus mismatch it
is being used to detect. Compare the bucket SET against the `_aggregate=false`
set: identical sets with different result totals is the signature.

Same shape as [[an-undeclared-field-is-invisible]] and
[[a-filter-on-a-non-property-matches-nothing]] — the feature answers, the
answer is about the wrong thing.

⚠️ Related, same endpoint: `@self[directory]=<peer>` answers `total: 0` on a
corpus where every row populates that field, and `_directory=<peer>` is
accepted and ignored. Source is displayable, not filterable.
