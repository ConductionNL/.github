---
name: strip-a-field-then-write-null-over-it
description: "A field stripped for security was also listed in the write-column map, so the strip became an explicit NULL write that DESTROYED the stored value on every save"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-02T12:34:50.521Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

OpenRegister `prepareObjectDataForTable()` (2026-08-02, or#2241). Two correct-looking
pieces of code combined into data loss:

1. `unset($metadata['authorization'])` — deliberate: per-object RBAC must not be
   writable by ordinary create/update calls.
2. `'authorization'` was ALSO in `$metadataFields`, and that loop resolves each
   entry as `$metadata[$field] ?? null`.

So the stripped key came back as an **explicit NULL**, the UPDATE named the column,
and the stored per-object rules were **destroyed on every save**. A `scope: private`
object became visible again as soon as anything saved it — and resolving an object's
folder calls `update()`, so **sharing an object was enough to un-private it**. The
Wave-12 Fix 5 per-object action overrides had therefore never survived an update.

🔑🔥 **"Strip it from the payload" is not "don't write it".** If the write builder
enumerates columns, a missing key becomes NULL. To leave a column alone you must keep
it OUT OF THE COLUMN LIST — `updateObjectInRegisterSchemaTable()` only sets keys that
are PRESENT, so omitting the field carries the stored value forward.

🔑🔥 **The tests that caught it asserted the CONSEQUENCE, not the mechanism.** Every
test asserting "the predicate contains X" passed. The two that failed asserted "the
object stays hidden from this user" — an outcome a user would notice. Prefer those.

⚠️ I first blamed the wrong layer twice: a stale in-memory entity (my probe HAD made
one stale, so the first reproduction proved nothing), then the update builder writing
NULL for missing keys (it does not). The discriminator was re-probing with a
**freshly-read** entity: it carried the value, and the column still ended NULL, which
located the loss in the prepare step.

Related: [[or-saveobject-put-semantic-nulls-omitted]] (same family — PUT
semantics nulling omitted props), [[or-per-object-authorization-leaks-on-list]]
(the same feature is ALSO ignored by both list emitters — broken twice over),
[[fixture-shaped-like-the-code-cannot-catch-shape-drift]].
