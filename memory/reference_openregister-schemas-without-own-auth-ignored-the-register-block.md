---
name: openregister-schemas-without-own-auth-ignored-the-register-block
description: "Before openregister #4249 two RBAC checks read only the schema's own authorization block, ignoring the register-level fallback: NULL-organisation rows vanished for non-admins, and hasPermission treated the schema as open"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found about 2026-10-02 (learniq portal news picker showed 0 schools for a teacher).
- `MagicRbacHandler::hasConditionalRulesBypassingMultitenancy()` read only `$schema->getAuthorization()`, while the list filter uses `resolveSchemaAuthorization()` (falls back to the register's block). On a schema without its own block, rows with no organisation disappeared for every non-admin.
- `hasPermission()` had the mirror bug and treated such schemas as open; it backs the global cross-schema search and `RelationHandler::filterByRbac()`.

Both fixed in openregister #4249 (together with Ruben's narrow NULL-organisation rule, see [[or-rbac-and-multitenancy-intent-2026-01]]). On older builds, workaround: give the schema its own authorization block (learniq #1605, School).

**How to diagnose:** compare `findAll` with multitenancy on and off.
