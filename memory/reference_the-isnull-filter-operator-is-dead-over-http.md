---
name: the-isnull-filter-operator-is-dead-over-http
description: "OpenRegister's `_isnull` filter was dead because the operator was missing from the mapper's vocabulary, not because of the strict comparison that looks like the bug; fixed 2026-09-04"
metadata:
  node_type: memory
  type: reference
  originSessionId: ff7cb96d-f669-4720-a480-84e702fe28a0
  modified: 2026-09-04T08:34:38.376Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**FIXED 2026-09-04 in openregister #3405.** Kept because the DIAGNOSIS is the reusable
part: the obvious cause was a decoy, and the first fix I wrote changed nothing.

## The decoy that nearly shipped

`SearchQueryHandler::cleanQuery()` has an `_isnull` branch guarded by `$value === true`.
A query string only ever delivers `"true"`, so it can never match. That looks like the
whole bug, it is a one-line fix, and **it changes nothing observable** — because
`cleanQuery()` has **ZERO production callers**. Only tests and the spec named it.

🔑 **`grep` for CALLERS before believing a method is the bug.** I had already written the
fix, the test and the commit message before the live instance showed the behaviour
unchanged.

## The real mechanism

What normalises a suffixed parameter is `buildSearchQuery()`'s underscore-to-nested
reconstruction: `?status_in[]=new` arrives as `status => ['in' => ['new']]`. `_in`,
`_notIn`, `_ne`, `_gte` etc. work **by accident of that**, because
`MagicSearchHandler::COMPARISON_OPERATORS` happens to hold those names. `isnull` was
absent, so `?assignee_isnull=true` became a nested bag no builder inspected and the
filter contributed **no condition at all**.

🔑 **Both spellings returning 0 was the tell.** An inverted operator answers correctly
for one of them. Measured over 13 tickets, 11 unassigned:

| query | before | after |
|---|---|---|
| `?assignee_isnull=true` | 0 | 11 |
| `?assignee_isnull=false` | 0 | 2 |
| `?assignee=IS%20NULL` | 11 | 11 |

## What is true now

- `isnull` is in `COMPARISON_OPERATORS` and handled in **all four** condition builders
  (QueryBuilder + raw-SQL UNION, object fields + `@self` metadata). Two implementations
  of one filter language: a fix landing on one side only makes behaviour depend on which
  query shape the caller hit.
- Value coercion is `filter_var(..., FILTER_VALIDATE_BOOLEAN)`. Raw truthiness would make
  the string `"false"` mean true.
- `cleanQuery()` is **deleted** — a second, dead filter language that made the spec look
  implemented.
- The literal `?field=IS NULL` sentinel still works and is what the fleet's queue pages
  use, since it works on instances predating the fix.

## ⚠️ `?ordering=` is ALSO dead, same shape

Documented in the same spec, implemented only in `cleanQuery()`. Over HTTP `ordering` is
read as a filter on a property no schema declares, adds `1 = 0`, and returns **zero
rows** (`?ordering=title` → 0 of 13). Use `?_order[<field>]=ASC|DESC`, verified working.

## The real operator list

`gte`, `lte`, `gt`, `lt`, `in`, `notIn`, `ne`, `isnull`. **`notIn` and `ne` DO work** —
I recorded the opposite in pipelinq's manifest and PR and had to correct it. An unknown
suffix is not an operator: it contributes nothing and is silently ignored.

Used by [[one-queue-is-a-filter-not-a-record]].
