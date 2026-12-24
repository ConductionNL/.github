---
name: or-crud-update-is-15x-a-create
description: "OR UPDATE costs 15x a create and DELETE 6x — 716/595 statements vs 251, all repeated register/schema resolution; search is FREE. Measuring only creates led me to defer the wrong fix"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-30T08:23:43.607Z
  hub: or-gotchas
  visibility: public
---

Measured 2026-07-30 with `openregister/tests/perf/object-crud.sh` (created for
this). PR openregister#2201.

| operation | wall median | minus instance floor |
|---|---|---|
| create | 1,477 ms | 525 ms |
| read (one) | 1,447 ms | 495 ms |
| **search** (list, limit 20) | 659 ms | **0 ms — never leaves the floor** |
| **update** | 9,080 ms | **8,128 ms (15× create)** |
| **delete** | 4,243 ms | **3,291 ms (6× create)** |

⚠️ Host load was 61.7 — absolute numbers inflated, **ratios** are the finding.

Statement counts do NOT inflate with load (PostgreSQL statement log scoped to
the request's backend pid + time window — the authoritative method):

| | statements | DB time |
|---|---|---|
| create | 251 | 194 ms |
| **update** | **716** | **2,672 ms** |
| **delete** | **595** | **1,781 ms** |

🔑🔥 **It is repeated RESOLUTION, not the write.** Same shape in both:

| statement | update | delete | create |
|---|---|---|---|
| register lookups | 66 | 64 | 24 |
| schema lookups (`uuid OR LOWER(slug) OR id`) | 51 | 51 | 15 |
| schema lookups (slug + `id IN`) | 42 | 42 | 9 |
| `information_schema.tables` probes | 27 | 27 | 9 |
| `getLiveMagicTables()` (lists ALL 2,728) | **12** | — | ~3 |

## 🔑🔥 The process lesson

I measured **only creates**, found the schema identity map worth ~11 ms there,
and **deferred it**. Measuring update/delete reversed that: it is 117
register+schema resolutions and 12 full table enumerations per update. I
deferred exactly the fix the other operations most needed.
**Budget per operation; never generalise from one verb.**

## Fixed

`getLiveMagicTables()` memoised per request → **12 → 3** enumerations per update
(3 not 1 because several MagicMapper instances participate; sharing them is a DI
change). `checkTableExistsInDatabase()` memoises **positive answers only** — a
negative can legitimately become positive mid-request
(`ensureTableExists()` creates then writes), and caching "no" breaks that write.

⚠️ The 27 `information_schema` probes were **NOT** reduced — they come from a
third path (likely Doctrine `IDBConnection::tableExists()`). Note
`RegisterService::magicTableExists()` already documents this same class of bug
costing **76 SECONDS** on a stats endpoint, so the pattern is solved in one
place and not others. Finding the third caller is open.

`RegisterMapper::find()` HAS a cache but keys it on `id:rbacFlag:mtFlag` — the
flags multiply the miss rate. Removing them from the key is **security-relevant**
(multitenancy changes which rows the query returns), so it needs the visibility
check applied to the cached value, not skipped. Not done.

Related: [[or-object-create-schema-fanout-and-union-planning]],
[[nc-basic-auth-password-costs-600ms-bcrypt-per-request]].
Plan: `openregister/openspec/changes/object-write-at-instance-floor/`.
