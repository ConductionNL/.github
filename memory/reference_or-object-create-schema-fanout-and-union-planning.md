---
name: or-object-create-schema-fanout-and-union-planning
description: "OR object create 13.7s -> 1.28s: the cost was NOT storage — 96% of schema reads came from DocuDesk's listener, and the 2,728-table union was reached via a widened fallback"
metadata:
  node_type: memory
  type: reference
  originSessionId: 700ce1db-96d9-43fd-9654-6072c78f51cd
  modified: 2026-07-29T15:08:43.652Z
  hub: or-gotchas
  visibility: public
---

One `POST /api/objects/{register}/{schema}` took **13.6-99.1 s** (six runs,
identical two-field payload). Fixed 2026-07-29 → **1,282 ms median**, of which
the write path itself is **183 ms median / 300 ms p95**.
PRs: openregister#2186, docudesk#350. Plan:
`openregister/openspec/changes/object-write-sub-500ms/`.

🔑🔥 **The cost was never storage. The DB insert was 76 ms throughout.**
It was all in the object-created event dispatch.

## The three real causes (none was what the proposal predicted)

**1. 96 % of all schema reads came from DocuDesk, not OpenRegister.**
`EnrichmentRunner` listens on object-created — i.e. runs inside an unrelated
app's save — and to answer the boolean *is enrichment enabled* called
`SettingsService::getAllSettings()`, which builds the **admin-settings page
payload** (every register + its schemas, OCR status, grondslag data).
**1,471 `SchemaMapper::find()` calls per create, on 1,471 DISTINCT schemas**,
so no cache could help. Fix = `getFeatureToggles()`.
🔑 A boolean check that reaches a "get everything" method is the pattern.

**2. The 2,728-branch UNION was reached through a WIDENED FALLBACK.**
`ObjectService::find()` retries on a miss and dropped the caller's **register**
along with its schema — so a legitimate "not in this register" answer was
produced by scanning the whole instance. The flow-resolver registry asks every
resolver in turn; each non-owning one paid a full scan to say "not mine".
Fix = keep the register, drop only the schema (+ `registerIdScope` on
`MagicMapper::find`/`findAcrossAllMagicTables`).

The union is 690 KB of SQL and its cost is **86 % PLANNING**:
`Planning Time: 3404.926 ms / Execution Time: 546.145 ms` returning 0 rows.
🔑 No index can reduce parse time — the fix is to not emit the statement.

**3. ~22 event listeners, 234-501 ms**, against a 76 ms insert.
`defer_object_events` (opt-in) moves the dispatch to a QueuedJob → 6-8 ms.

## 🔑🔥 Deferring side effects WITHOUT carrying identity DELETES them

The first deferred-dispatch implementation was a **flawless no-op**: job ran,
threw nothing, logged nothing, and produced **ZERO** CloudEvents where inline
produced one. A background job has no session, and OR reads are
organisation-filtered against the session user → every listener that consults
the register sees an empty instance and skips. Carry the acting user in the
job payload and `setUser()` before dispatch (release in `finally`).
Same root as [[talk-bot-bridge-gotchas]]'s "bg job has NO session".

## 🔑🔥 920ms of EVERY request is app boot — wall-clock budgets are meaningless

Bracketed on the same instance with the same auth (or#2187 adds
`WritePhaseProbe::stamp()`, absolute offsets from `REQUEST_TIME_FLOAT`):

```
status.php     (no app boot)     47 ms
capabilities   (full app boot)  970 ms
```

One create, wall 1,464 ms:

| stamp | at | |
|---|---|---|
| `or.register.in` | 122 ms | NC core + apps before us |
| `or.boot.in` | 903 ms | **+781 ms of OTHER APPS registering** |
| `or.boot.out` | 928 ms | our own boot: 25 ms |
| `ctrl.create.in` | 964 ms | +36 ms routing/middleware |
| `flush` | 1,357 ms | +393 ms the actual write |

🔑 **964 ms of a 1,464 ms request elapses before the controller is entered.**
92 enabled apps × ~10 ms each. 24 are Conduction fleet apps. Not the DB (boot
issues almost no queries), not opcache (0 OOM/hash restarts, 91 % hit rate) —
pure PHP autoload + DI, 92 times. **No write-path change can move it**; a
~20-app instance would land near 200 ms and a create would then be <500 ms
end-to-end.

## Earlier framing of the same fact

An authenticated request doing **no object work** (`/ocs/v2.php/cloud/
capabilities`) costs **864-1,099 ms** here — Nextcloud boots all **92** enabled
apps per request. That is larger than a 500 ms budget. It is PHP-side (boot
issues almost no queries) and NOT opcache thrashing (3,395/16,229 keys, 0 OOM
restarts, 0 hash restarts, 91 % hit rate).
🔑 Measure **wall minus floor, in the same run**, or you are measuring how many
apps are installed. `tests/perf/object-create.sh` does this.

⚠️ Counter deltas from `pg_stat_*` are **database-global** — concurrent cron
polluted mine (18 schema scans + 356 commits per 4 idle seconds). Also: a
parallel session's ad-hoc `DO $$ ... 'Claude CLI'` scan across all 2,728 tables
ran 11 minutes and inflated every number; check for neighbours before trusting
a measurement.

⚠️ **Never sample `pg_stat_activity` from a client whose stdout is a pipe that
can close** — a backgrounded `docker exec psql` whose pipe closed on a harness
timeout SIGPIPE'd a backend: `terminated by signal 13: Broken pipe` → `all
server processes terminated; reinitializing`, ~40 s outage. Redirect to files.
An in-DB pl/pgsql sampler also needs `pg_stat_clear_snapshot()` per iteration.

⚠️ **opcache `revalidate_freq=60`** — every code edit needs ~60 s before a web
request sees it. Three probes appeared "not called" purely because of this.

Still open: task 7 (one transaction — 132 commits/create, was 12,541), tasks
2/3/4 (schema identity map), 6 (uuid→(register,schema) index table).
