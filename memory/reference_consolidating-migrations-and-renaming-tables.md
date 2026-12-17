---
name: consolidating-migrations-and-renaming-tables
description: How to squash a Nextcloud app's migrations into one and rename its tables, and which parts Doctrine reconciles for you
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

Done 2026-09-08 for keepiq (33 tables, 35 migrations to 1), versioniq (2 tables, 5 to 1)
and integriq (20 to 1, 15 legacy tables dropped).

**The declared schema must come from a replay, never from the live database.**
`occ db:schema:expected --sql` replays every migration and prints the fresh-install
schema. The live DB has drifted and is the wrong source. `--output=json` CRASHES
fleet-wide on a `CURRENT_TIMESTAMP` default (`ConversionException`); `--sql` works.
Then diff the generated PHP field by field against that dump: keepiq came out 33
tables / 309 columns / 78 indexes, zero differences.

⚠️ The dump reflects the code the CONTAINER has mounted, which is a workspace checkout
that may be on a stale feature branch. Diff `lib/Migration/` against the branch you are
shipping before trusting it.

**What Doctrine reconciles, and what it does not** (`lib/private/DB/Migrator.php::getDiff`):
- tables and sequences NOT in the target are REMOVED FROM THE SOURCE SCHEMA, so they are
  excluded from the comparison, not dropped. Legacy tables therefore need an explicit
  `DROP TABLE IF EXISTS`.
- indexes on a table the target DOES declare are reconciled: old names dropped, new
  created. So renaming 78 indexes by hand is unnecessary.
- PostgreSQL sequences and primary-key constraints keep the OLD name after
  `ALTER TABLE ... RENAME TO` and are NOT reconciled. Rename them explicitly.

**Mechanics.** `ISchemaWrapper` has no `renameTable`, so rename with raw SQL in
`preSchemaChange`. MySQL/MariaDB need `RENAME TABLE`; postgres and sqlite take
`ALTER TABLE ... RENAME TO`. `IDBConnection::getPrefix()` is NOT on the public
interface (phpstan catches it) — use `IConfig::getSystemValueString('dbtableprefix','oc_')`,
which is what `Migrator::getFilterExpression()` reads too. `IResult` has no
`fetchFirstColumn()`.

**Migrations DO take constructor injection.** `MigrationService::createInstance()` calls
`\OCP\Server::get($class)`. Several fleet docblocks claim otherwise and are wrong.

**Deleting old migration files is safe.** `getMigrationsToExecute()` iterates files on
disk and skips known versions, and `shallBeExecuted()` is a plain membership test, so
stale `oc_migrations` rows are inert and a new name runs whatever its sort order.

**Name limits** (`ensureOracleConstraints`, only when info.xml declares NO `<database>`):
table name >27 unprefixed is rejected, and a DEFAULT-NAMED primary key is rejected at
>=23 — the tighter of the two, and the one that kept keepiq's `<database>` entries
load-bearing after the rename fixed the 27 case.

Rehearse the rename on a `pg_dump` copy of the real database before shipping: all tables
moved, per-table row counts identical, sequences and primary keys followed, and an insert
through a renamed sequence still issues ids. See [[a-guard-test-must-be-mutation-checked]].
