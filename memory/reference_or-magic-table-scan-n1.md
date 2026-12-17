---
name: or-magic-table-scan-n1
description: "A bare-UUID object lookup scanned EVERY magic table (1,010 queries per lookup) — fixed with a chunked metadata-only UNION (or#376)"
metadata:
  node_type: memory
  type: reference
  originSessionId: a1ecb193-0805-4664-92de-b64c1078e13f
  hub: or-gotchas
  visibility: public
---

`MagicMapper::findAcrossAllMagicTables()` issued **one query per magic table**. On the dev instance (~1,010 live magic tables) a single object lookup by bare identifier cost **~1,013 queries**:
```sql
SELECT * FROM "oc_openregister_table_<N>"
WHERE (("_id"=?) OR ("_uuid"=?) OR ("_slug"=?) OR ("_uri"=?)) AND ("_deleted" IS NULL)
```

**Trigger:** ANY lookup of an object by identifier with NO register/schema context. `ObjectService::findObjectWithContext()` passes null register+schema → MagicMapper falls back to the scan. E.g. openbuild's icon endpoint called OR's `fileService->getFile(object: $uuid)` (bare UUID) → **one 556-byte SVG cost 1,166 SQL queries**. This saturated the DB and produced NC's "Capabilities of X took 12 seconds" FATALs and 400MB-RAM requests — symptoms that looked like unrelated core/perf noise.

**Fixed in or#376** — two-phase locate-then-fetch: a **chunked (100/query) UNION ALL selecting ONLY `(table-name literal, _id)`** with `LIMIT 1` to find WHICH table holds the identifier, then a single `SELECT *` on that one table.
- Live-measured: icon **1,166 → 108** queries (magic-table hits 1,013 → 14); MCP `tools/list` **3,050 → 81**.
- ⚠️ Must select metadata columns only, chunked + LIMIT — a previous full-row cross-table UNION caused an **OOM**. Magic tables have different column sets, so `SELECT *` can't UNION anyway; the shared metadata cols (`_id` bigint, `_uuid`, `_slug`, `_uri`, `_deleted`) can.
- `_id` is **bigint**: bind `-1` (PARAM_INT) when the identifier isn't numeric, else a UUID string type-errors against the int column.
- Codebase already flagged this: `HandoffService` calls it "prohibitively slow"; `LockHandler` routes around it. `findMultipleAcrossAllMagicTables()` already used a (unchunked) metadata UNION.

**Verify a lookup didn't silently fail:** openbuild serves a *bundled fallback* SVG on miss — also HTTP 200. Compare bytes/md5 against `img/app.svg` (264 B) / `app-dark.svg` (267 B); the real icon was 556 B.

Measuring query counts live: `oc_admin` is NOT superuser — use `psql -U nextcloud` (superuser) to `ALTER SYSTEM SET log_statement='all'` + `pg_reload_conf()`, then grep `docker logs conduction-postgres` for `execute ...:` (NC uses **prepared** statements, so they log as `execute`, not `statement`). Always set it back to `'none'`.
