---
name: or-tableexists-and-bare-uuid-n1
description: "Two OR slowness N+1s — IDBConnection::tableExists() rescans information_schema per call, and getFile()/find() by bare UUID scans every magic table."
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: or-gotchas
  visibility: public
---

Two independent OR performance traps, both diagnosed live 2026-07-13 (76-register / 1,231-schema / 1,960-magic-table dev instance). Sluggishness was NOT the app — host load avg was 25–32 on 14 cores from other sessions' `bfs` `find /` scans + agent fleet — but two real N+1s hid underneath.

**1. `IDBConnection::tableExists()` is NOT cheap.** It goes to Doctrine's schema manager, which re-reads `information_schema.tables` on EVERY call. Called once per schema inside a loop (`RegisterService::getSchemaObjectCounts`), that was 1,231 full scans of a 1,960-table catalog → `GET /api/registers?_extend[]=schemas&_extend[]=@self.stats` took **76s** (0.9s without the extend). Sampling `pg_stat_activity` mid-request: 16/18 samples were the same introspection query. Fix: read the catalog ONCE per request into a `name=>true` map (or#381). These scans DON'T show in NC's "executed N queries" log — the count stayed 4,144 while wall time fell 9×, because introspection bypasses the query counter. **Trust `pg_stat_activity` sampling, not the query count.**

**2. Resolving an object/file by BARE UUID scans every magic table.** `FileService::getFile(ObjectEntity|string $object)` — given a STRING calls `objectMapper->find($uuid)`, and a bare UUID carries no register/schema, so OR UNION-scans all 1,960 tables to find the owner. openbuild's IconService fetched the entity, serialized it, THREW IT AWAY, passed the UUID → ~2s per icon, twice per page load (openbuild#168). Same family as [[or-magic-table-scan-n1]] (or#376). **If you hold the entity, pass the entity.** Only pass an ObjectEntity though — `findAll()` also yields plain arrays, which `getFile()` rejects with a TypeError.

**3. `MagicStatisticsHandler::getStatistics()` enumerates EVERY register/schema pair** then filters to one register, and its count routes through `searchObjects()` with RBAC applied (NOT a raw COUNT — you cannot derive register totals by summing raw UNION counts). Worse: `countObjectsInRegisterSchemaTable` **CREATES the magic table if absent** — a GET stats read has table-creating side effects (likely why the instance had 1,960 tables). Only cheap win taken: request-scoped register/schema entity cache for the repeated `find()`s.

**FOLLOW-UPS (same day, deeper profiling):**
- 🔥 **or#382 — or#381 shipped a REGRESSION.** `magicTableExists()` derived the prefix from `getQueryBuilder()->getTableName('')`, which returns the literal `*PREFIX*` placeholder (resolved to `oc_` ONLY when a query is EXECUTED through NC's DB layer — a raw information_schema string never is). LIKE `*PREFIX*openregister\_table\_%` matched **0 tables** → getSchemaObjectCounts returned **0 for every schema** in prod. Register-level total (different path) stayed correct so it hid. Fix: anchor on the `openregister_table_` marker (`LIKE '%openregister\_table\_%'`), key the cache from the marker onward, never compute a prefix. **Lesson: getTableName() is for BUILDING queries NC executes, NOT for reading the prefix.**
- ⚡ **or#383 — the endpoint counted objects TWICE.** Register-level `ObjectEntityMapper::getStatistics(registerId, schemaId:null)` per register (~4.7s of 7s) recomputed counts index() ALREADY had per-schema ($statsByRegisterId UNION). Derived register total = sum(per-schema total−deleted) → ~7s→~4s (76s→4s overall, 19×). **Isolate cost by patching the deployed controller to short-circuit a call + time it — objects=4.7s, logs=0.5s, proved instantly.** Semantics change (user-approved): `getStatistics` counted ORPHAN physical tables (openregister_table_R_S where S no longer in R.getSchemas()); derived scopes to linked schemas → 11/76 register totals drop. That's MORE consistent (register total == its per-schema breakdown, which could silently disagree before). `total` = LIVE (excl. soft-deleted).
- ⚠️ **Mount-desync struck AGAIN mid-session** ([[devenv-custom-apps-mount-desync-fix]]): postgres container OOM-died (host load 25–32 from other sessions' `bfs find /` + test-container churn), openregister came back as empty tmpfs. Recovery: `docker start conduction-postgres` → `docker restart nextcloud` (re-attaches mounts; named volume preserves config) → `occ maintenance:mode --off` → `app:enable`. **Do NOT `app:disable` during desync — it triggers appstore-download-not-found and won't re-enable.** `docker cp` INTO a bind-mounted container path writes THROUGH to the host checkout (that's why deployed fixes survived; also why they can land on another session's wip branch).

Meta-lessons:
- **Three N+1s stacked** — each only became visible in sampling after the one in front was fixed. Re-sample after every fix; don't assume the first cause was the only one.
- **`SchemaMapper::find()` resolves `WHERE uuid=? OR slug=? OR id=?`** — no covering index. A `find()` in any hot loop is a smell; use `findMultipleOptimized(ids)` (keyed by id) or a request cache.
- Test-fake drift again ([[or-objectservice-findall-signature-and-fake-drift]]): openbuild's `FileService` stub declared `getFile(string $object)`, narrower than the real `ObjectEntity|string|null` → passing the entity (the whole fix) threw ONLY in tests. A stub that narrows the real signature hides the bug it should catch.
