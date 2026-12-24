---
name: a-filter-on-a-non-property-matches-nothing
description: "OpenRegister's `findAll(['filters' => ['id' => …]])` addresses JSON properties, so filtering on `id` returns an empty set for every value — and the caller reads that as \"not found\" without logging."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-16T16:38:07.558Z
  hub: evergreen-refs
  visibility: public
---

shillinq#569, fixed 2026-08-16 (PR #570). First-time setup reported
`completed: true` for all five steps while `GET /api/administrations/context`
returned `{"administrations":[],"activeAdministrationId":null}` — for every user,
on every install, with nothing in the log.

**Two defects stacked.**

1. `findAdministration()` filtered `findAll(['filters' => ['id' => $x]])`.
   `filters` addresses the object's **JSON properties**; `id` is the
   ObjectEntity's own identifier, not a property. So the filter ran against a
   field that does not exist and matched **nothing for every value, valid uuids
   included**. Measured:

   ```
   findAll(filters.id = '<real uuid>')            -> 0 rows
   findAll(filters.id = 'ADM-001')                -> 0 rows
   findAll(filters.administrationCode='ADM-001')  -> 1 row
   find('<real uuid>')                            -> the record
   ```

2. Nothing anywhere created the `AdministrationMembership` that access is
   granted by. Seeding the parent record is not enough.

🔑 **The `find()` vs `findAll(filters)` split is the trap.** `find($uuid)` is the
single-object lookup; `filters` is for properties. Mixing them fails **silently**
in the direction that reads as "absent".

🔴🔥 **MY OWN FIX HAD THE SAME BUG ONE LAYER DOWN.** I tried `find()` first with a
fallback filter, but let the failure reach the method's outer catch —
`find('ADM-001')` **throws** `DoesNotExistException`, it does not return null, so
the fallback never ran. The tell: the grant reported
`{"granted":true,...}` and the context was **still empty**. 🔑 **a fix that
reports success and changes nothing looks exactly like no fix at all** — re-run
the end-to-end check, don't trust the first green.

🔑🔥 **PICK THE ID SPACE THE REST OF THE SYSTEM ALREADY USES.** I first wrote the
membership on the uuid (the "more correct" id). But `buildContext()` echoes it
back as `activeAdministrationId`, the app-config holds the **code**, ~20 call
sites scope on the code, and `ci-seed.sh` stamps fixtures with
`activeAdministrationId` — falling back to the literal `ADM-001`. The uuid would
have stranded every seeded fixture and reddened unrelated specs.

⚠️ **opcache served the old bytes and the change read as a no-op.** First
verification showed no difference at all; `revalidate_freq=60`. The tell was the
**response shape** — the new `membership` key was absent from `detail`. Restart
the container before concluding a PHP edit did nothing.

⚠️ **A workaround can be the documentation of the bug.** `ci-seed.sh` already
carried a comment saying `init-administration` "seeds the Administration record
without one [a membership], so this is the expected state" — the defect was known
and routed around, not filed. Grep the test fixtures for prose about the thing
you are debugging.

## It was never one site — 49 of them, 38 in guards (2026-08-16, shillinq#871)

Same bug found again in `FiscalYearContextService::loadAdministration()` (fixed
in PR #870): `fiscalYear: null` on the BBV dashboard, so the FY label
(`v-if="scope.fiscalYear"`) never rendered and REQ-BBVW-006's fiscal-year
inheritance was silently dead. Then the sweep:

```
grep -rn "'filters' => \['id'" lib/ | grep -vE ":[0-9]+:\s*(\*|//|/\*)"
```

**49 live sites — 38 in `lib/Lifecycle` guards**, 8 services, 3 controllers.
⚠️ **A plain grep over-counts**: 4 matches were docblocks *warning* about this
shape in already-fixed files. Exclude comment lines before quoting a number.

🔴🔥🔥🔥 **THE HTTP API ANSWERS `?id=…` AND PHP DOES NOT.** The list endpoint maps
`id` onto the entity column, so the identical lookup looks **healthy probed over
the wire** and returns nothing in PHP. I nearly concluded the code was fine on
the strength of a curl. Verified per schema, filtering by each row's own real id:
`Receipt 1→0`, `Administration 1→0`, `BudgetBBVMapping 1→0`. **Probe in the
layer the code runs in.**

🔑🔥🔥 **A GUARD THAT CANNOT FIND ITS OBJECT STILL RETURNS A VERDICT.** Every one
of those 38 reads as careful — `if ($found === []) { log info; return false; }`.
That not-found branch is not a safety net, it is **the only path**: the real rule
is dead code. Fail-closed blocks legitimate work; fail-open is worse. **A
graceful "not found" handler is what makes this invisible.**

🔴🔥🔥 **THE UNIT TEST'S FAKE HAD THE BUG'S OWN ASSUMPTION.** `FiscalYearContextServiceTest`
built a fake ObjectService matching `filters` against plain array keys — so it
treated `id` as filterable exactly like the broken code, and **passed on broken
code**. Fixing the service turned 3 tests red. Made the double mirror the engine
(a filter containing `id` matches nothing; `find()` throws on a miss), then
added a guard whose fixture has **no `id` key at all**. 🔑 **Proved it can fail:
reintroduced `filters.id`, watched it go red, restored.** Before trusting any
test over this class, check whether its double shares the assumption.

Related: [[or-gotchas]] · [[e2e-measured-against-an-unbuilt-unonboarded-app]] · [[test-doubles-pinned-to-a-signature-that-moved]]
