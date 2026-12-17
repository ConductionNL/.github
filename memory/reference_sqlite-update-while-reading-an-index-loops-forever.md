---
name: sqlite-update-while-reading-an-index-loops-forever
description: "On SQLite, a migration that loops over a SELECT cursor and updates an indexed column on the same connection can loop forever (PDO SQLite does not buffer); found in nextcloud/tables #3488, 12 GB WAL in 12 h."
metadata:
  node_type: memory
  type: reference
  hub: hub_patterns-ci-gates-and-tooling
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-12-07T09:00:14.714Z
  visibility: public
---

nextcloud/tables #3488 (reproduced 7 Dec 2026): upgrading 2.2.0 to 2.5.0 on SQLite never finished; the database grew from 200 MB to 12 GB. Cause: `Version2020Date20260513185340::fillViewUuids()` and `Version2200Date20260819000000` do `SELECT id FROM views/tables`, loop over the cursor, and write a time-ordered uuid per row. SQLite answers the SELECT from the new `uuid` index (covering), PDO SQLite does not buffer the result, so every updated row sorts after the cursor and comes up again: an endless loop. The open read also stops SQLite from checkpointing the WAL, so the log grows without bound ("database is locked" in the web UI). One row is enough. MySQL, MariaDB and PostgreSQL buffer the result set and are not affected.

**Rule:** in any migration or repair step that updates rows it is iterating, read the ids first (`fetchAllAssociative()`, close the cursor), then update. Test migrations against SQLite with at least one row, not only the CI's main database.

Evidence and patch: `~/tables-lanes/triage/3488-findings.md`, `~/tables-lanes/triage/3488/3488-fix.patch`. Related: [[nextcloud-tables-maintainer-preferences]].
