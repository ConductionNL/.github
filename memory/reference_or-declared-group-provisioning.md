---
name: or-declared-group-provisioning
description: "OR now creates the NC groups a configuration declares (PR #2449). The OAS slot securitySchemes...scopes already existed but was WRITE-ONLY — OasService emitted it, nothing ever read it, ExportHandler never emitted it at all. Groups stay free-form/unprefixed; create-only, never seeds members."
metadata:
  node_type: memory
  type: reference
  originSessionId: d9e7a3e6-8f7c-40da-8dda-fa5cf8460afe
  modified: 2026-08-12T12:36:39.309Z
  hub: or-gotchas
  visibility: public
---

**Decision (Ruben, 2026-08-12):** apps declare RBAC groups in the OAS-shaped
`register.json`; OR creates any that don't exist. Groups stay **free-form and
UNPREFIXED** — two apps declaring `behandelaars` converge on one NC group **by
design**, so a declaring app must not assume it owns what it declared.

## The gap it closes
🔑 `PermissionHandler::hasGroupPermission()` decides by **membership test alone**,
so a group that was never created and a group nobody belongs to are
**indistinguishable — both deny everyone, silently, no error anywhere.** A typo in
an `authorization` block reads exactly like working access control.

## The slot already existed and was write-only
⚠️🔥 `components.securitySchemes.oauth2.flows.authorizationCode.scopes` —
`OasService.php:304` emits it (derived from every schema's authorization via
`extractSchemaGroups()`, incl. **property-level** rules + register cascade).
Grepping the whole app that key appeared **exactly once: the write.** Nothing read
it, and `ExportHandler` never emitted it → export→import silently dropped every
declaration. `decidesk` had worked around it with a prose-only
`x-openregister.x-decidesk-rbac-scopes` block nothing reads.

## Shape (PR #2449, `feature/manifest-declared-groups` → development)
- `Service/Authorization/RbacGroupCollector` — array-based, so ONE parser serves
  raw import JSON and live entities. **Deliberately does not walk a rule's
  `match`** (its values are field names/literals — recursing invents groups from
  data), and treats `roles` as a MAP whose **keys are role names, only values are
  groups**. Filters `admin` (built-in, short-circuited) + `public` (pseudo-principal).
- `GroupProvisioner` — create-only, idempotent, **never deletes, never seeds
  members**. `inventory()` reports members **`null` not `0`** when
  `IGroup::count()` returns `false` (uncountable LDAP backend) — 0 would report a
  populated group as empty.
- `GroupReconciler` + hourly `GroupReconcilerJob` — sweeps **live** registers/
  schemas, so it covers virtual OpenBuild apps and hand-deleted groups.
  ⚠️ passes **`_rbac: false, _multitenancy: false`** — from cron there's no user
  and no active org, and a filtered `findAll()` reports a clean pass over rows it
  never read.
- Import-time provisioning runs **BEFORE the content-hash skip** in
  `ImportHandler::importFromJson()` — the skip means "stored data already matches",
  which says nothing about whether the groups still exist.
- Declared set persisted to `IAppConfig` as `declared_groups_<appId>` (mirrors the
  adjacent `imported_config_<appId>_hash`) — **no entity field, no migration.**

## Caveats
- ⚠️ A created group is **EMPTY, so it still denies everyone.** The win is that
  typos/drift become impossible and the group is assignable; an admin must
  populate it. The admin UI for `inventory()` is **NOT built yet**.
- ⚠️ The ExportHandler scope map is **derived** from definitions the document
  already carries → hands the importer nothing it couldn't derive. Its value is an
  explicit self-describing declaration at parity with the API spec. **Don't
  overclaim it as fixing a lossy round-trip for provisioning.**
- Templated per-object scopes (decidesk `decidesk:body:{id}:chair`) stay
  projector-owned; static declaration can't cover them.
- **Not built:** admin UI · hydra gate asserting every authorization-block group
  appears in the scope map · the fleet repair-hook fixes
  ([[install-hook-is-the-only-unconditional-repair-hook]]).

🔑 Test lesson: my first round-trip test read through `fromDocument()` and stayed
**green with the export change reverted**, because `fromDocument()` re-derives the
same groups from the definitions. It had to read through `fromScopeMap()` to pin
anything. **A control that fails only SOME of your tests is telling you which ones
are vacuous.**
