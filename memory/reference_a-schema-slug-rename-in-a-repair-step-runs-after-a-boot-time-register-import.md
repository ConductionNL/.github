---
name: a-schema-slug-rename-in-a-repair-step-runs-after-a-boot-time-register-import
description: "On Nextcloud 35 an app's register import in boot() runs before every repair step (AppManager loads the app first), so a schema slug rename done as a repair step finds the new schema already imported and strands the data; do the rename in a database migration"
metadata:
  node_type: memory
  type: reference
  hub: or-gotchas
  visibility: public
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-12-18T12:48:49.545Z
---

Measured 18 Dec 2026 with laptop upgrade tests (throwaway NC 35.0.4 + postgres containers, released app with data, then the PR build):

- filinq#2924 renamed `document` -> `managedDocument` with no migration: the 5 documents and 3 types stayed in the old schemas, the import created empty new ones and imported the seed types twice, nothing errored.
- A repair step (the stackiq RenameCollidingSchemaSlugs pattern) did not help in filinq: `AppManager::executeRepairSteps()` calls `loadApp()` first, filinq's `RegistrationBootstrap::boot()` imports the register when its version is newer, so the step found both slugs and refused.
- A migration (`postSchemaChange` calling the renamer) runs before the first `loadApp()` and worked: rename in place, data and links intact, no duplicate seeds.
- stackiq#2809 is safe with a repair step because stackiq imports only in its InitializeSettings repair step, which runs after the rename (test PASS).
- Also seen: a PR version like `0.3.0-dev.1` sorts below installed dev builds `0.3.0-dev.2026...`, so Nextcloud treats it as a downgrade and runs no upgrade.

**How to apply:** before approving a schema slug rename, check where the app imports its register. Import in boot() means the rename must be a migration. Ask for a laptop upgrade test from the released version with data before it merges.

Related: [[or-gotchas]]
