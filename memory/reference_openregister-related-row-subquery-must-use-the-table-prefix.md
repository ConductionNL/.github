---
name: openregister-related-row-subquery-must-use-the-table-prefix
description: "OpenRegister's `_referenced`/`_related` row filter wrote raw SQL against openregister_table_<r>_<s> without Nextcloud's oc_ prefix, so it answered 500 (SQLSTATE 42P01) on any prefixed install; a table-exists guard passed while the query stayed broken."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Seen 17-18 Oct 2026 on DqSubsidie (Beschikkingen/Voorschotten tabs).
- #4678's `RelatedRowExistsClause::render()` took the table name from `MagicTableHandler::getTableNameForRegisterSchema()` and embedded it as raw SQL. Raw SQL gets no prefix, so Postgres looked for `openregister_table_23_281` while the table is `public.oc_openregister_table_23_281`.
- First diagnosis ("the schema has no objects, so no table") was wrong; #4682 added a table-exists guard (returns `1 = 0`) and the 500 stayed. Real fix #4684 uses `*PREFIX*openregister_table_<r>_<s>` and a test that runs the filter on SQLite with `oc_` tables.
- The earlier OR tests checked the generated SQL text, never executed it on a prefixed database.
**Why:** a guard that passes and a green unit test both described the wrong layer.
**How to apply:** for any new OR raw-SQL query path, use `*PREFIX*` or `MagicMapper::getFullTableName()` and test on a prefixed DB. When a filter 500s, read the server log SQLSTATE before theorising. :8080 sees the fix only after its openregister mount moves past the merge.

Related: [[openregister-dotted-filter-on-a-reference-is-silently-misread]]
