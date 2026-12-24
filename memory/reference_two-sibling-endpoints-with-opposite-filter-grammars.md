---
name: two-sibling-endpoints-with-opposite-filter-grammars
description: "OpenRegister's objects and aggregations endpoints spell filters oppositely, and each answers the other's shape with a confident wrong number"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6dd7d729-c1e7-4fb0-9e2e-ca278a033932
  modified: 2026-09-11T07:20:48.673Z
  hub: or-gotchas
  visibility: public
---

**OpenRegister's objects endpoint and its aggregations endpoint use OPPOSITE
filter grammars, and neither errors on the other's spelling.** Measured
2026-09-11 on the humaniq register, `TimeEntry`, ground truth 9 rows, 8
`origin=manual` and 1 `origin=migration`:

| query shape | aggregations `value` | objects rows | truth |
|---|---|---|---|
| `filter[origin]=manual` | **8** right | **0** wrong | 8 |
| `filter[origin]=migration` | **1** right | **0** wrong | 1 |
| `origin=manual` | **9** wrong | **8** right | 8 |
| `origin=migration` | **9** wrong | **1** right | 1 |

- `/api/objects/{register}/{schema}` wants BARE keys. An unknown `filter[x]` is
  read as a filter on a property literally named `filter[x]`, which nothing has,
  so EVERY such query returns the empty set.
- `/api/objects/aggregations/{register}/{schema}/value` wants `filter[x]`. A bare
  key is DROPPED, so you get the count for the whole register while believing you
  scoped it. That is the harder one to notice: the number is plausible and merely
  too large.

🔑 **A caller summing the empty set renders `0`, which is exactly what an object
with no rows renders.** humaniq's hours leaf did this: it read
`filter[domainObjectType]=…` against the OBJECTS endpoint and would have shown
`0` hours on every object forever. The tile it replaced used the same spelling
against the AGGREGATIONS endpoint, where it is correct. One repo, one spelling,
opposite outcomes.

🔑 **The aggregation cache key is built from the params the endpoint RECOGNISED,
not the ones it received**, so `?origin=manual` and `?origin=nonsense` share a
cache entry and both answer `9` with `cached:true`.

**How to not be caught:** never trust a filter's shape, measure it. Ask
unfiltered, then filtered, and check the parts sum to the whole. A filter that
returns 0 and a filter that returns everything are both answers a wrong spelling
gives you.

Filed as ConductionNL/openregister#3611. The valuable fix is not accepting both
spellings, it is REFUSING an unrecognised filter key with a 400 that names it.

Instance of [[a-green-instrument-is-not-a-present-feature-adr-115]]. See also
[[or-gotchas]].

**17 Oct 2026, a missing operator:** the aggregations (grouped count) endpoint could not filter on "field is empty", while the objects endpoint can. Quick-filter chips and their counts therefore drew nothing on any page scoped to an empty field, such as dossiq's queue of unassigned cases (DqTeamwachtrij), with no error. The fix (same is-empty semantics on aggregations) went to lane L30 in OpenRegister. Before building counts over a list page, test each filter the page uses against BOTH endpoints.
