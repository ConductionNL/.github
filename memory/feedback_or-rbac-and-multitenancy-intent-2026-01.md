---
name: or-rbac-and-multitenancy-intent-2026-01
description: "Ruben's January 2026 design rules for OpenRegister RBAC: read-public schemas skip multitenancy unless _multi=true, logged-in users keep public rights, unowned objects belong to the default organisation, rules are CRUD with conditions"
metadata:
  type: feedback
  node_type: memory
  hub: or-gotchas
  harvested_from: prompts-2026-01.md
  visibility: public
---

Rules Ruben stated while building softwarecatalog on OpenRegister, 2026-01-06 to 2026-01-27:

- **Object endpoints carry no admin requirement**; access is decided by RBAC (2026-01-06). All
  `SettingsController` and settings sub-controller endpoints are admin only.
- **Schema with no authorization** = normal object: full RBAC within multitenancy.
  **Schema with read public** = readable by everyone and multitenancy no longer applies (2026-01-20).
- **`_multi=true` lets the caller force multitenancy back on**; it only adds a filter on
  `_organisation` = the user's active organisation, on top of RBAC, and RBAC must not override it (2026-01-25, 2026-01-27).
- **A logged-in user also has every right the public has** (2026-01-25).
- **Every user always has an active organisation.** OpenRegister creates a default organisation
  on activation and, as a fallback, when one is looked up and missing. Objects, schemas and
  registers created without an organisation get the default one; an object with no organisation
  is visible to admins only (2026-01-12, 2026-01-19).
- **Published schemas and registers are always readable** (2026-01-19).
- **Conditional authorization keeps CRUD as the top-level split**; each action holds conditions,
  which can be just a group or a group plus match conditions on object values (2026-01-22).
- **Property-level rules throw a validation error instead of silently stripping the field**, the
  rules apply on create too, with organisation matching as the only exception (2026-01-22).

Newer memory changes two of these. `@self.published` is deprecated; publishing is now RBAC, see
[[publish-is-rbac-not-self-published]]. And on 2026-08-20 anonymous callers got 0 rows even from
read-public schemas, see [[register-baseline-public-is-not-anonymous-access]]. Treat this list as the intent and measure the behaviour.

**Why:** these are the semantics the softwarecatalog schemas in `softwarecatalog_register.json` were configured against.
**How to apply:** when RBAC or multitenancy behaviour looks wrong, compare it with these rules first, then probe with real users and no query filters.

Related: [[or-property-authorization-exempts-superusers]], [[or-empty-authorization-block-is-open-omission-closes]], [[organisations-profiles]]

Correction/extension (c16bbb9a): Ruben decided about 2026-10-02 (openregister #4249) a NARROW rule: on a schema WITHOUT its own authorization block, a caller whose register-level role grants the action may also see rows with NULL `_organisation`; other organisations' rows stay hidden; an explicit `_multi` keeps the strict filter; schemas with their own block are unchanged; an empty-string organisation is not "no organisation". He rejected the wider version (a register grant lifts the organisation filter entirely) because on a multi-school instance instructors would read other schools' records on learniq's 52 schemas without own rules. This refines "an object with no organisation is visible to admins only" for granted groups on such schemas. See [[openregister-schemas-without-own-auth-ignored-the-register-block]].
