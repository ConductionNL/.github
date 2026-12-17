---
name: or-mdm-trust-and-repair-step-writes
description: "Trust config = OR MDM survivorship, NOT Doriath. OR shipped trust_configuration_register.json with no importer. Repair steps cannot write OR objects without _rbac:false, and CANNOT update system-owned objects at all (folder guard)."
metadata:
  node_type: memory
  type: reference
  originSessionId: d31d822d-acee-4ae2-9341-c888bdf430c1
  hub: or-gotchas
  visibility: public
---

## "Trust" is an OpenRegister/MDM concept, not a Doriath one

⚠️ Two different things share the word:
- **MDM trust** (`trust-configuration` register, schema `trustConfiguration`) = *which SOURCE is authoritative for a given attribute* — survivorship / golden record. Lives entirely in **OpenRegister**: `lib/Service/Survivorship/` (`TrustTierResolver`, `SurvivorshipResolver`, `SourceRecordResolver`), `Service/Merge/MergeService`, `Service/Quality/`. Row = `(entityType, attribute, sourceSystem) → trustTier` (gold|silver|bronze|discard) + `freshnessDecayDays` + `effectiveFrom`. Trust is **per ATTRIBUTE, not per system** (KvK = gold on legal address, worthless on mobile). `kvk-api` / `shillinq-debiteuren` are **sourceSystem slugs**, not registers.
- **Doriath** = the **secrets/PKI vault** + credential broker (SecretService, EncryptionSuite, CertificateAuthority, JWT app-auth). It has **ZERO** trust/MDM/survivorship code and doesn't even store data in OR registers (plain NC mappers). Do NOT move MDM trust into Doriath.

**The bug (07-12):** OR shipped `lib/Settings/trust_configuration_register.json` but registered **no importer** — the only descriptor in `lib/Settings/` without one. Register never existed → `SurvivorshipRecomputeListener::loadTrustRows()` swallows the failure and returns `[]`, so **trust tiers were silently never applied**; pipelinq's seed failed loudly ("Did expect one result but found none"). Fix = `ImportTrustConfigurationRegister` (or#356) + docs `docs/Features/master-data-management.md` + webinar issue or#349.

## 🔥 Repair steps and OR object writes

A repair step runs from `occ` with **no user session** → OR resolves the actor to `Anonymous`:

1. **RBAC denies the write**: `User 'Anonymous' does not have permission to 'create' objects in schema 'X'`. Fix = `saveObject(..., _rbac: false, _multitenancy: false)` and `findAll($config, _rbac: false, _multitenancy: false)`. Established pattern (`SeedAppVirtualSchemas`, `BackfillSystemOwnerCommand`, pipelinq's `NormaliseTicketTitle`). ⚠️ An RBAC-filtered *read* returns **nothing**, so a step can silently report "no objects present".
2. 🔥 **You CANNOT update a `__system__`-owned object from a repair step.** Its folder is unreachable → `FolderAccessDeniedException: Access to folder 'NNNN' is denied for the acting user`. `_rbac:false` waives the *object* check, not the *file* one. Passing `currentUser:` (an admin, à la `ImportHandler::resolveActingUser()`) does **not** help — the folder lives under `__system__`, not admin. `assertFolderIsAccessible()` is `final` and documented as default-deny that MUST NOT be weakened. **Therefore: never key a migration's idempotency on a marker written back to the source.** Key it on the **target** (e.g. the created case records `notes.migratedFromId`). Getting this wrong = the target is created, the marker write fails, and **every re-run duplicates the target**.
3. **Reading an object and writing it back unchanged FAILS validation**: unset properties come back as `null`, and the schema types them (`uitkomst` is a `string`). `array_filter($obj, fn($v) => $v !== null)` before the write. (Same family as [[or-magicsearchhandler-datetime-drift]].)
4. A **live** object carries an **empty** `deleted` block, not a null one — a soft-delete guard must test `empty()`, not `!== null`, or it skips *every* object.
5. 🔥 **A JSON-string property comes back HYDRATED as an array on read.** You write `notes` as `json_encode(...)` (a string); OR returns it decoded. `json_decode((string) $notes)` on the array → `null`. So a target-keyed idempotency check that reads `notes.migratedFromId` back silently found nothing and **still duplicated on every run**. Accept both: `is_string($x) ? json_decode($x, true) : $x`. This is the SAME trap as #3 (write-shape ≠ read-shape) and it defeats the target-keyed fix from #2 if you miss it. ⚠️ **In-process unit fixtures carry the STRING shape, so a `savedCases`-replay test passes while the live array-shape path fails** — test the array shape explicitly.

## pipelinq AVG→DSAR (plq#388)

Never migrated anything. Beyond the RBAC/folder issues: `ARTICLE_TYPE` was keyed `art-15` but the enum is `art-15-inzage` → every lookup missed and defaulted to `'access'`, so an **erasure request would be filed as an access request**; `DENIAL_GROUND` keyed on slugs vs the real `art-23-lid-1-sub-*` enum → legal basis erased; `redactieActie` indexed by `verzoekId` but its parent is `bewijsItemId` → `redactions[]` always empty. ⚠️ **The unit fixtures used the same wrong keys as the buggy map, so the suite was green against a mapper that mistyped every request.** Also: pipelinq's `tests/Stubs/Service/ObjectService.php` had drifted from the real signature — passing `_rbac:` by name threw "Unknown named parameter", swallowed into a warning.

Addendum (c16bbb9a, learniq #1585, 2026-10-01): a repair step that saved an object back WITH its read-back `@self` metadata block was refused "Access to folder denied for the acting user" (5 portal-created ExcuseRequests). Stripping `@self` before `saveObject()` fixed it (`BackfillExcuseRequestTeachers`). In back-fill or migration steps save only data fields.
