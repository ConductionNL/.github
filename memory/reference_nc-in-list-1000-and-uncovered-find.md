---
name: nc-in-list-1000-and-uncovered-find
description: "NC QueryBuilder caps IN() at 1000 expressions (Oracle) — unchunked batches error every request; and SchemaMapper::find()'s uuid-OR-slug-OR-id lookup is index-uncovered"
metadata:
  node_type: memory
  type: reference
  originSessionId: a1ecb193-0805-4664-92de-b64c1078e13f
  hub: or-gotchas
  visibility: public
---

Two traps hit when de-N+1-ing OpenRegister (or#384, or#388).

## 1. `IN()` is capped at 1000 expressions — chunk every batch
Nextcloud's QueryBuilder refuses >1000 expressions in an `IN()` list (an **Oracle** limit it enforces for everyone). Exceeding it logs, per request:
- `More than 1000 expressions in a list are not allowed on Oracle.` → **ERROR**
- `Undefined array key 0` in `lib/private/DB/QueryBuilder/QueryBuilder.php` → PHP **warning**

**The classic own-goal: you fix an N+1 by batching, and the batch itself blows the ceiling.** This instance has 1,233 schemas, so `SchemaMapper::findMultipleOptimized()` tripped it on EVERY registers-with-stats request. Not just noise — the query is *rejected outright on Oracle*.

Rule: any `createNamedParameter($ids, PARAM_INT_ARRAY|PARAM_STR_ARRAY)` whose list is **caller-supplied / unbounded** must `array_chunk(..., 1000)`. Bounded lists (lifecycle states, enum filter values) are fine. Fixed in or#384: `SchemaMapper` + `RegisterMapper::findMultipleOptimized()`, `EntityRelationMapper::findEntityIdsByValueForFiles()` (a dossier can hold >1000 files).

## 2. `find()` by identifier is index-uncovered — a per-unique-entity cache is NOT enough
`SchemaMapper::find()` resolves with `WHERE uuid = ? OR (LOWER(slug) = ?) OR id = ?` — **no index covers that OR**. A request-scoped cache removes *repeat* fetches but still issues one uncovered query per **unique** entity (~1,231 on the registers list). Batch instead: `findMultipleOptimized(ids)` = one `WHERE id IN (...)`.

⚠️ **`findMultipleOptimized()` matches on `id` ONLY** — it cannot resolve a uuid or slug, and it applies **no RBAC and no organisation filter**. So when swapping `find()` → batch:
- keep a `find()` **fallback** for non-numeric ids (uuid/slug) and for ids the batch doesn't return (orphans, which must still throw `DoesNotExistException`);
- check the RBAC delta first. Here it was safe *only* because `find()`'s `_rbac` branch is a **no-op** — `verifyRbacPermission('read','schema')` is commented out ("@todo remove this hotfix for solr"). Do not assume that stays true.

## Measuring query counts on this instance — don't trust `docker logs conduction-postgres`
Postgres statement logging captures **all** traffic in the window; with parallel sessions/agents hitting the same instance the count is badly contaminated (I read 9,791 when the real figure was 1,101). **Use Nextcloud's own per-request counter** — it logs `Controller X::y executed N queries.` — that is per-request and authoritative.

Related: [[or-magic-table-scan-n1]] · [[or-tableexists-and-bare-uuid-n1]]
