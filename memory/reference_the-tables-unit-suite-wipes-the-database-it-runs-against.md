---
name: the-tables-unit-suite-wipes-the-database-it-runs-against
description: Running nextcloud/tables' full PHPUnit suite inside a live instance container deleted every tables_* row of that instance; the DatabaseTestCase cleans up by deleting whole tables.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

Measured 2026-10-07 on the `tables-dev` instance (:8097). I ran `vendor/bin/phpunit -c tests/unit/phpunit.xml`
inside the Nextcloud container because the suite needs `lib/base.php` from an installed server. It went green
(311 tests) and afterwards `oc_tables_views`, `oc_tables_contexts_*`, `oc_tables_shares` and the welcome table
were EMPTY, with two `Comprehensive Sort Test Table` fixtures owned by `user1` left behind.

`tests/unit/Database/DatabaseTestCase.php` (used by Row2MapperTest, Row2MapperFilterTest, EntityVirtualPropertiesTest)
cleans up with `$qb->delete($table)` over every `tables_*` table, no WHERE clause. It assumes a throwaway CI database.

🔑 Run that suite only against a throwaway instance you can rebuild (`docker compose -p … down -v`), or run single
test FILES that do not extend DatabaseTestCase. Never run it in a container whose data you want to keep, and never
on the shared :8080. It reads exactly like a passing suite: the only symptom is a 404 on data you created earlier.

Related: [[stand-up-a-throwaway-instance-to-run-the-e2e-suites]], [[a-tool-result-is-model-input]].
