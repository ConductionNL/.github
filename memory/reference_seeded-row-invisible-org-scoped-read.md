---
name: seeded-row-invisible-org-scoped-read
description: "A repair step that seeds a row with no organisation writes an orphan invisible to every tenant — the write succeeds, the read is org-scoped, and the step's own idempotency check sees the orphan and never re-seeds."
metadata:
  node_type: memory
  type: reference
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**hermiq#140, 2026-08-04.** `SeedHydraTriageFlow` "wrote nothing on a clean
install" for weeks. It wrote fine. The row was UNREACHABLE.

`FlowService::findAll()` scopes every read by organisation
(`findAllFlows(organisation:)` → `WHERE organisation = :org`). The repair step
sets `owner: null` and **never sets `organisation`**, so the row lands NULL-org
and no equality predicate can match it.

🔑🔥 **Self-sealing.** The step's own idempotency check reads the MAPPER
directly (no org filter), finds the orphan, concludes "already present", and
never re-seeds. Reinstall and upgrade cannot repair it.

🔑🔥 **Two investigations read "store is empty" as "the write failed" — the
exact opposite.** Distinguish them by asserting BOTH:
- what the writer BELIEVED (an app-config breadcrumb the step records), and
- what the store CONTAINS (the list API).
Checking only the first reported the bug as FIXED. Checking only the second
says "empty" and points you at the wrong half.

⚠️ **A repair step has no user session — so it has no ORGANISATION either, not
just no owner.** Any `IRepairStep` seeding into an org-scoped or owner-scoped
store has this shape. Related: [[shared-e2e-job-never-succeeded-and-irepairstep-rbac]]
(same root: repair steps run as nobody).

🔑 **The fix is a tenancy DECISION, not a null to fill in** — picking an
organisation decides whose tenant a seeded row belongs to. Options: don't seed
at install (ship a template the user instantiates, which supplies owner AND
org); seed per organisation on org creation; or make `app`-scoped built-ins
visible regardless of org (a wider blast radius). Escalated rather than guessed.

🔑 **Make an install-time failure legible**: repair steps log into output a
50-line CI tail discards. Record the outcome + exception CLASS to app config
(`occ config:app:get <app> <key>`), then have an e2e read it.

## ✅ FIXED 2026-08-04 (hq#145 / #146)

**There IS a default organisation to use at seed time.** The seed now scopes to
`OrganisationService::getDefaultOrganisationUuid()`, falling back to
`ensureDefaultOrganisation()` which SELF-PROVISIONS ("Default Organisation") on
an instance fresh enough to have none — so a repair step CAN resolve one without
a session.

🔑 And when none resolves it now writes **NOTHING**. An absent row is
recoverable (next run seeds it); an orphan is not — it blocks its own re-seed
forever while reporting success. **Refusing to write beats writing unreachable.**

⚠️🔥 **Two test doubles hid this, both the same defect as the bug itself:**
- `tests/Stubs/Db/Flow.php::__call()` returned null for EVERYTHING, discarding
  every setter — so "does the seed set field X?" was unanswerable and would have
  hidden the FIX as readily as the bug. Made it round-trip (what the real
  `Entity::__call` does).
- `tests/Stubs/Service/OrganisationService.php` lacked the methods the seed
  calls → `createMock()` raised "method does not exist". Same stub-drift as
  `ObjectEntity::getUuid()`.
🔑 **When a stub silently swallows writes, a whole class of assertion becomes
impossible to write — and its absence reads as "nothing to test here".**

e2e went 30 passed/5 skipped → **33 passed/3 skipped**; the 2 restored
assertions were skipped on the wrong diagnosis.

**Second instance, learniq example sets (2 Nov 2026):** rows shipped under `x-openregister.seedData.objects` are built by `ImportHandler::importSeedDataObjects()` and inserted directly through the routing mapper, so no organisation is ever set and any `@self.organisation` in the set JSON is ignored (only the generated `demo` set, which goes through `saveObject()`, gets one). With no authorization block anywhere, org-less rows are hidden; they only show where the register grants through a named role. SIG ruled this intended ("an object with no organisation is visible to admins only"), so the fix belongs in the data/loader: learniq#1963 resolves `OrganisationService::ensureDefaultOrganisation()` before writing, stamps every row of the set that has none after import, and fails loudly (no rows written, occ exits non-zero) if no default org resolves. A plain reload repairs existing org-less rows; do not `example-set:remove` first.
