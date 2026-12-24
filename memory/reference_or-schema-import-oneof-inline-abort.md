---
name: or-schema-import-oneof-inline-abort
description: "An inline oneOf/allOf/anyOf constraint in an app's register aborts the ENTIRE OR schema import with a TypeError — silently freezing that app's schema evolution"
metadata:
  node_type: memory
  type: reference
  originSessionId: 11c30c71-bfd9-41df-8d1e-f43b9c09126e
  hub: or-gotchas
  visibility: public
---

**An inline `oneOf`/`allOf`/`anyOf` constraint schema aborts the whole OpenRegister
register import.** OR's `SchemaMapper::resolveAllOf/resolveOneOf/resolveAnyOf` assumed every
entry is a **string schema identifier** and passed each to `loadSchema(string|int)`. But
JSON Schema allows an **inline schema object** there — e.g. an XOR constraint
`oneOf: [{required:[a], not:{required:[b]}}, {required:[b], not:{required:[a]}}]`. Passing
that array to `loadSchema()` throws `TypeError: Argument #1 must be of type string|int,
array given`, which aborts `importFromApp` → the register import silently fails.

**Symptom:** an app's schema changes (fragments, new properties, `authorization`) stop
landing on the instance, and `oc_appconfig.imported_config_<app>_version` stays frozen at
an OLD version (openconnector was stuck at 0.2.19 while the app was 0.2.21 — three releases).
Found 2026-07-14 via openconnector `lti_deployment.oneOf`. Fixed in **or#392**: each
resolver skips non-string/int entries.

**How to detect:** `occ maintenance:repair` warns `SchemaMapper::loadSchema(): Argument #1
($identifier) must be of type string|int, array given`. Or compare
`imported_config_<app>_version` (in oc_appconfig, appid=openregister) against the app's
`appinfo/info.xml` version — if the recorded version lags, the import is failing.

**Related gotcha:** even a WORKING import does NOT update an existing schema's `properties`
(create-only) — see [[or-object-fields-leak-secrets-to-any-user]]. And the
fragment/deepMerge path (`InitializeRegister::deepMergeConfig`) recurses into nested objects
(lists append, assoc arrays recurse), so a fragment CAN add a key to an existing property —
but only on a fresh install where the schema is created from the descriptor.
