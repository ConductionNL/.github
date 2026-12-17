---
name: postschemachange-never-runs-on-a-fresh-install
description: "A Nextcloud migration's postSchemaChange is skipped entirely on a first-time install, and the migration is still recorded as executed — so any data copy or DDL living there silently never happens and never retries"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1dc07e4d-ce7a-43ea-9609-e468fcb93429
  modified: 2026-08-29T16:18:47.190Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**`postSchemaChange()` NEVER RUNS ON A FIRST-TIME INSTALL, and the migration is
marked EXECUTED anyway.** Anything living there — a data copy, a raw `ALTER
TABLE`, a backfill — silently does not happen, and never retries.

`lib/private/Installer.php`:

```php
$ms->migrate('latest', $previousVersion === '');   // ← 2nd arg is $schemaOnly
```

`$schemaOnly` is **true whenever the app has no recorded previous version**, and
`MigrationService::migrateSchemaOnly()` calls `changeSchema()` on every step and
**nothing else**, then marks every step as executed:

| hook | fresh install (`migrateSchemaOnly`) | upgrade (`executeStep`) |
|---|---|---|
| `preSchemaChange`  | ✗ | ✓ |
| `changeSchema`     | ✓ | ✓ |
| `postSchemaChange` | **✗** | ✓ |

🔑 **Put anything that must hold on every install in `changeSchema`.** It is the
one hook both paths run, and its returned schema IS applied
(`migrateToSchema($targetSchema)`) — so `$table->dropColumn()` works there. In
`postSchemaChange` the schema is never applied, which is why raw
`executeStatement` DDL is used there instead.

## What it cost (2026-08-29, openregister #3063)

`Version1Date20260818230000` renamed `oc_openregister_verwerkingsactiviteiten`'s
13 Dutch columns to English: add in `changeSchema`, copy + drop in
`postSchemaChange`. On every fresh install the English columns were added, the
Dutch ones survived, and `naam`/`doelbinding`/`rechtsgrond` are `notnull =>
true`. Current code writes only the English names, so **every insert failed
forever** — 238 in one dossiq CI run, taking its case-edit E2E with it.

The table carries all 33 columns. Its error message names only the Dutch column,
which reads like a code bug and is actually a migration that half-ran.

## The instruments that said nothing

- **Nothing was logged.** No exception: nothing failed. The hook was not called.
- **`oc_migrations` says the migration ran.** It records the step as executed, so
  it can never re-run and self-heal.
- Reproduced locally, which is what settled it: the live table had the same 33
  columns as CI.

⚠️ **Two wrong causes I proved false before finding it** — see
[[would-the-instrument-say-the-same-thing-if-it-were-broken]]:

1. *"The raw DDL uses MySQL backticks and this is Postgres."* True of the SQL —
   `psql` rejects `` ALTER TABLE `x` `` — but **false of the code path**:
   `Connection::executeStatement` → `finishQuery()` →
   `AdapterPgSql::fixupStatement()` does `str_replace('`', '"', …)`. Testing
   SQL in `psql` bypasses the layer that rewrites it.
2. *"A later migration's stale schema resurrects the dropped column."*
   `postSchemaChange`'s closure builds a **fresh** `SchemaWrapper` from the live
   DB, so the guard would have passed. The hook was simply never invoked.

🔑 Both were plausible and both were reasoned, not measured. The answer came
from reading `MigrationService` itself.

🔴 **Fleet-wide:** any app migration doing work in `postSchemaChange` has this
hole. Worth a sweep — `grep -rl "function postSchemaChange" */lib/Migration/`.

Related: [[a-class-that-exists-is-not-a-class-that-runs]] ·
[[an-instrument-that-ran-is-not-evidence]]
