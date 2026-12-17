---
name: openbuild-app-composition-and-export
description: "What an OpenBuild application binds, what its export carries, and the agent→app edge that already exists (agent.applicationSlug)"
metadata:
  node_type: memory
  type: reference
  hub: hub_platform
  visibility: public
---

**OpenBuild has no DB layer** — an `Application` is an OpenRegister object
(register `openbuild` id **206**, schema **28**; agents are schema **5060**).

## What the export carried before 2026-08-15
`ExportJobService` accepted exactly one collection (`dataRegisters`) and
`ExportService::generateAppZip()` was copy template → resolve placeholders →
`bundleDataRegisterSchemas()`. **Nothing else.** Exporting `hydra-console`
produced 3 schemas and none of the flows/agents the app is built from.

## 🔑 agents ALREADY point at their app — do not add a second edge
The `agent` schema carries **`applicationSlug`**, and `AgentsController` resolves
an app's agents through it. Adding an `agents` array to `Application` would be a
second edge for the same relationship pointing the other way — two facts that can
disagree with nothing to arbitrate. Resolve agents by querying
`applicationSlug`; only **flows** needed a new binding.

## Gotchas hit while implementing
- ⚠️ **Existing applications cannot be re-saved** to test schema changes:
  `An app's type is immutable once created` and `A hybrid app's slug is
  read-only` refuse it — 8/8 attempts, none by schema validation. Copying a
  payload to a new slug hits the same guards.
- ⚠️ **openbuild tests STUB OpenRegister** (`tests/stubs/openregister-stubs.php`,
  autoload-dev maps `OCA\OpenRegister\` → `tests/Stubs/`). A new OR class used in
  code needs a stub there **and** a `referencedClass` entry in `psalm.xml`.
- ⚠️ `php:8.3-cli` has **no zip extension** → 8 spurious `Class "ZipArchive" not
  found` errors. Run openbuild's suite in the `nextcloud` container instead.
- ⚠️ `composer install` needs `--ignore-platform-reqs` (lockfile mismatch).
- ⚠️ The scaffold's repair step is registered `<post-migration>` — runs on
  install **and** every upgrade, which is what seeding needs.
- 🔴 A test that writes fixtures into `lib/Resources/template/` passes as the
  file owner and **fails as www-data**. Inject the directory.
