---
name: openregister-listener-refusal-is-always-422-and-reads-omit-empty-values
description: "Four OpenRegister API behaviours that made a correct app look wrong: a listener veto is always HTTP 422, reads drop empty values unless _empty=true, a boolean false filter returns no rows, and updating an object you cannot read answers 404."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

Measured on openregister development (e80cd62, early Oct 2026) during the integriq DSO and dossiq job work:
- **Listener veto status is fixed.** `ObjectsController` create, update, patch and postPatch return a hard-coded 422 when a pre-save listener refuses (around lines 3380, 3764, 4003, 4173). Only `destroy` reads `errors.status`. An app cannot answer 409 for a duplicate; put the reason in the body and spec 422.
- **Reads omit empty values.** An array stored as `[]` comes back absent/null unless the caller passes `_empty=true`. integriq's `mappedCaseTypes` looked like `null` while the database row held `[]`. Check the row or use `_empty=true` before "fixing" the writer.
- **A `false` boolean filter matches nothing.** dossiq's queue sources filtered `isFinalStatus => false`; OpenRegister answered 0 rows, so every queue and digest was empty for weeks.
- **Update on a hidden object is 404, not 403.** An ordinary user updating a record they cannot read gets 404 because the object is hidden first; nothing is written. Access-rule tests should expect 404 on read and update, 403 on create.

Related: [[or-empty-authorization-block-is-open-omission-closes]] [[the-instrument-answers-about-something-adjacent]]

- 2026-10-10 harvest (session 996cca68): the boolean `false` filter bug is fixed by openregister#4564 (merged ~2026-10-10); a filter on `false` now returns the matching rows (66 calls in 12 apps worked without change). On instances with an openregister older than that merge the old behaviour still applies, so check the version before relying on it.
