---
name: a-mocked-database-hides-a-required-column
description: "launchpad's importer never set created_at/updated_at, so every insert failed and was reported as 'skipped'; CI's PHPUnit ran in stub mode, so the one real-database test SKIPPED there and nothing noticed"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

2026-09-11, launchpad #612 then #617.

**Dashboard import had never landed a dashboard.** `ImportService` left
`created_at` and `updated_at` unset, both NOT NULL on the dashboards and
placements tables. Every insert failed, and the importer reported each one as
**"skipped"**, so the command exited 0 and the admin page said it worked. The
store install (#607) hands its payload to the same importer, so no store
install had ever landed either.

Every unit test mocked the database layer, so none of them could see it.

🔑 **The lane that would have caught it did not run.** CI's PHPUnit used stub
mode, so the one real-database test (#611's cascade) SKIPPED in CI. A skip
reads exactly like a pass in the summary line. One line in `phpunit.xml`
(`PHPUNIT_USE_NC_BOOTSTRAP=1`) makes CI boot the Nextcloud it already installs:
head run 1705 tests, **0 skipped**, versus the stub base at 1696 with 1 skipped.
Read the TEST COUNT AND THE SKIP COUNT, not "OK".

🔑 **The sweep that finds the rest:** take the required columns (NOT NULL, no
default) from the live schema, list every insert site, and compare. 73 columns
against 33 sites found two more silent failures: Confluence import never saved
a dashboard (exiting 0, "Imported 0 dashboards, skipped 1"), and a role
permission saved without a `name`.

Mutation contrast to demand from any write-path test: leave a required column
unset, and show the database test reddening (SQLSTATE 23502) while the mocked
tests stay green, 24 of 25, 14 of 14, 7 of 7, 21 of 21.
