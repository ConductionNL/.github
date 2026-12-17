---
name: or-authorization-conditions-that-resolve-to-nothing-widen-to-everything
description: "In OpenRegister access control a condition that resolves to nothing, is unparseable or is unqualified fails open; every such path must refuse or emit an explicit FALSE (Sep 2026 fixes)"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Found while building scoped access on 18-19 Sep 2026:
- openregister #3874: a department-matrix row that resolves to no values must be dropped whole; the SQL builder drops an empty `$in` and the grant then applies to everything.
- #3923: deny-all must emit `FALSE` and bypass `TRUE`, never `''`; an empty predicate AND-ed into a WHERE admits every row. Inside `EXISTS (...)` an unqualified `_owner` binds to the OUTER query if the inner table lacks the column: no error, wrong row tested. Always qualify (`buildRbacConditionsSql()` `columnPrefix`).
- #3920: an unresolvable condition reference must throw; `not(missing)` evaluates true. `$before` must be absent on create, never null, or `$before.x == null` matches every create.
- #3909: the filter parser refuses malformed shapes; a dropped filter returns the unfiltered set.
- #3913 scoped API tokens: `hasGroupPermission()` returns true for `admin` and the object owner BEFORE reading the block, so a narrowing must intersect past both bypasses. Probe with an admin holding a read-only token.
- #3874/#3878: an unknown key in an authorization block is read as a verb and the schema is refused at save; new markers go in `CONTROL_KEYS` with a test.

**How to apply:** for every new OR condition or scope path, test the empty, unresolvable and malformed inputs and assert a refusal.

Related: [[or-empty-authorization-block-is-open-omission-closes]], [[or-property-authorization-exempts-superusers]]
