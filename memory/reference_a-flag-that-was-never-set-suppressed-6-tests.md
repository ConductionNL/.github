---
name: a-flag-that-was-never-set-suppressed-6-tests
description: "openconnector's storage_migrated was never set on a fresh install, so 6 e2e specs skipped forever and hid a live 500. Fixing the flag turned a green E2E leg red — and the unit test that should have caught the 500 was green because it stubbed the call AFTER the one that throws."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-12T08:39:38.588Z
  hub: hub_gates-tests-e2e-and-coverage
  visibility: public
---

2026-08-12, openconnector #1180 → #1224 → openregister #2441.

## The chain

`openconnector.storage_migrated` gates `SynchronizationContractProvider::isEnabled()`.
Two migrations tried to set it and **both did it from `postSchemaChange()`** —
including one added *specifically* to fix the fresh-install case, which put the
fix in the one hook a fresh install skips.

🔑 **Nextcloud core, measured not assumed:** `Installer::installAppLastSteps()`
calls `$ms->migrate('latest', $previousVersion === '')`, so a FIRST install
passes `$schemaOnly = true`. `MigrationService::migrate()` routes that to
`migrateSchemaOnly()`, which calls **only `changeSchema()`** and then marks
every version executed — `preSchemaChange`/`postSchemaChange` never run and
**never will**. The same method guards `repair-steps.post-migration` behind
`$previousVersion !== ''`. **`repair-steps.install` is the only hook that runs
unconditionally on a first install** (Installer.php:570).

⚠️ **openconnector declared no `<install>` block at all.** Nor do opencatalogi,
docudesk or procest — only openregister does. Fleet-wide hazard.

⚠️ `InitializeRegister`'s docblock claimed it was *"wired under both `<install>`
and `<post-migration>`"*. Only the second was ever true — same family as
[[a-guard-cited-as-authority-that-never-ran]].

## What the flag was hiding

Setting it moved the E2E leg from **20 skipped / 158 passed / 0 failed** to
**14 skipped / 160 passed / 4 failed**. Six specs had been dark; two passed,
four failed.

Two of the four were a **live 500**, reproduced on the dev instance:

    GET .../objects/{r}/{s}/00000000-0000-0000-0000-000000000000/integrations/sync-contract
    → 500 DoesNotExistException: Object not found in magic table

🔑🔥 **`ObjectService::setObject()` is NOT a setter** — it calls
`objectMapper->find()` and throws. In `ObjectIntegrationsController::guardObjectAccess()`
it sat one line ABOVE the `try` whose catch already returned 404. The
`getObject()` the catch covered is only reachable once `setObject()` has
succeeded, **so the catch was placed one line past the throw it needed to
cover.** A real object returns a clean `200 {"items":[],"total":0}`; only a
missing one 500s.

## 🔑🔥 The test that was green over it

`testIndexDeniesInaccessibleObject` — right name, right endpoint, green — could
not catch it. It stubs `getObject()` alone, and **on a mock `setObject()` is a
silent no-op**, so the throwing path was unreachable from the suite.

**Ask of any guard test: does the double reproduce the throw, or only the call
that comes after it?** The fix was a `missingObjectService()` that throws from
`setObject()` the way the real one does.

## How to apply

1. **A skipped test is not a passing test, and a skip CONDITION nobody ever
   satisfies is a test that has never run.** Count skips between branches:
   20 → 14 was the whole discovery.
2. **Fixing a flag is a behaviour change with a blast radius.** Expect the
   newly-un-skipped tests to fail, and treat that as the fix WORKING. Do not
   merge it as though it were inert — #1224 was put back to draft.
3. **Mock the interface, not the implementation you remember.** Mocking
   `OCP\DB\IResult` is what surfaced that `fetchAssociative()` only reached the
   interface in NC 33 while openconnector advertises `min-version="32"` — 8
   live call sites, one of which swallowed the resulting Error into a
   `catch (\Throwable)` and reported "-1 / unsafe to drop" for every table.
4. ⚠️ **Read the DEPLOYED source, not a checkout that looks like it.** I nearly
   filed `ResultAdapter::fetchAssociative()` as non-existent off
   `workspace/server`, which is an older tree; the running NC 34 container has
   it. `docker exec` the container.

Related: [[broken-code-is-load-bearing-for-security]],
[[a-guard-cited-as-authority-that-never-ran]],
[[my-own-measurements-outran-their-evidence]].
