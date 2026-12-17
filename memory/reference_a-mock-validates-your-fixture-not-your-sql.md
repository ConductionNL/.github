---
name: a-mock-validates-your-fixture-not-your-sql
description: "A mocked result set returns whatever key the test wrote, so unit tests cannot see a wrong column name — my repair step queried `id` on a shard table whose PK is `_id` and reported \"rewrote 0 rows\" as success."
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-24T17:35:06.230Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

shillinq tranche 2, 2026-08-24. I wrote `RenameMandateCommitmentKinds`, a repair
step that rewrites Dutch values inside a JSON array column. 18 unit tests, 50
assertions, all green. phpcs, phpstan, psalm green.

It could never have worked. The SQL was

    SELECT id, `kind_commitment` FROM `oc_openregister_table_14_434`
    UPDATE ... WHERE id = ?

🔴🔥 **There is no `id` column.** OpenRegister prefixes every CONTROL column of a
per-schema shard table with an underscore — `_id`, `_uuid`, `_slug`, `_uri`,
`_version`, `_register`, `_schema`, `_owner`, `_organisation` — and leaves only
the schema's own properties bare. (OpenRegister's OWN tables,
`openregister_schemas` / `openregister_objects`, DO use bare `id` — so the two
conventions sit side by side and a step touching both must switch.)

🔑 **A mocked `IResult` hands back whatever key the test wrote.** My fixture said
`['id' => 7]`, so `$row['id']` resolved and every test passed against SQL
Postgres would have rejected. **A fixture agreeing with the code it tests is not
evidence.** The column name is a fact about the DATABASE; no mock in the suite
is obliged to know it.

🔴 **And the failure was silent.** The SELECT throws → my own fail-soft catch
swallows it → the step prints `rewrote 0 mandate row(s)`. Which is ALSO exactly
what a correct step prints on an instance with nothing left to migrate. Same
shape as [[a-catch-that-returns-the-legitimate-value-hides-the-bug]].

**Found by running it against a real Postgres** on a disposable rig that
happened to hold two mandates with Dutch values: buggy version printed
`rewrote 0`, fixed version printed `rewrote 2`, unmapped members survived, and
an immediate re-run printed `rewrote 0` (genuine idempotency, not mocked).

🔑 **The test that can hold this asserts the SQL TEXT**, not the behaviour:

    assertStringContainsString('SELECT _id, ', $source);
    assertStringNotContainsString('WHERE id = ?', $source);

Ugly, and the only thing a unit test can do here.

⚠️ **Restart the container after editing a repair step** — opcache serves the
stale class and the first run shows the OLD behaviour. I nearly recorded a fix
as ineffective because of this. Same for `appinfo/routes.php`: a new route 404s
as before until the container restarts.

⚠️ **Verify the file you edited is the file the container mounts.** I edited
`~/shillinq-t2` while the rig mounted `~/shillinq-rename-rig/app`;
`docker exec grep -c` on the mounted path is the cheap check.
