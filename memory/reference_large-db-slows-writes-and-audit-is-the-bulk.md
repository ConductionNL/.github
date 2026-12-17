---
name: large-db-slows-writes-and-audit-is-the-bulk
description: "Identical inserts are 1.94x slower into a 516k-row table than an empty one (index maintenance) — and audit_trails is 28% of the DB from 34,681 rows with no retention"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-14T21:10:19.088Z
  hub: or-gotchas
  visibility: public
---

2026-08-14, measured for "will our enormous production databases slow writes?".
Full analysis → `/home/rubenlinde/fleet-board/LOGS-AND-DB-GROWTH-2026-08-14.md`.

## Yes — 1.94x, and it is the INDEXES

Control: two tables `CREATE TABLE x (LIKE oc_openregister_table_65_222 INCLUDING
ALL)` — identical 49 columns, identical **13 indexes**. One empty, one filled
with 516,459 rows. Same 2,000-row insert into each, alternating:

    empty        131.9   92.0  129.5 ms
    516k rows    222.4  238.2  226.2 ms

Nothing about the statement changed; only how much was already there. 13 B-trees
to descend and split, each deeper as the table grows. This is what made
`process_objects` drift 2.12 → 3.85 ms/object over one session.

## The biggest table is not data — it is the audit trail

    audit_trails   3,254,448 rows   3,404 MB   ← 28% of a 12 GB database
    contracts        515,272 rows     416 MB
    sync_log             489 rows      42 MB
    call_log           9,809 rows      23 MB

Split: heap 1,135 MB + **indexes 625 MB** + TOAST 1,633 MB. One row's `changed`
payload is **61,910,691 bytes — a single 62 MB audit entry.**

⚠️ **Row-count correction.** I first recorded this table as **34,681 rows** — the
SIZE was right, the count was wrong by **94×**. That inverted the shape of the
problem: 34k rows at 3.4 GB reads as *few, enormous rows* (cap the payload);
3.25M rows at ~1 KB each is *volume* (retention + partitioning). Same megabytes,
opposite remedy. **Re-read the count before reasoning from the ratio.**

## 🔴🔥🔥 The retention purge had NEVER once run — 0 of 3,254,448 rows purged

`AuditTrailMapper::clearLogs()` tombstones expired rows by blanking six columns
to NULL. **`changed` (json) and `user` (varchar) are NOT NULL**, so the statement
threw on every single run — and its own `catch (\Exception)` logged and swallowed
it. 13,472 rows were already past `expires`; `purged_at` was non-null on **zero**
rows since 2026-05-29.

✅ Fix is a data change, not a migration: `changed => '{}'`, `user => ''`. Both
destroy the payload/identifier as completely as NULL while satisfying the
constraint. Proven with a rolled-back control pair — OLD shape `ERROR: null value
in column "changed"`, NEW shape `UPDATE 1`.

🔑 **A caught exception makes a broken job indistinguishable from a job with
nothing to do.** The only thing that discriminated was counting `purged_at IS NOT
NULL` — which was 0.

## Answer: partition, do not extract

Moving logs to files/object storage fixes writes and breaks stats — and the
stats are why the rows exist. **Native time partitioning** (`PARTITION BY RANGE
(created)`, monthly) fixes both: inserts land in a small current partition so
write cost stops scaling with history, `SELECT` is unchanged so stats keep
working, and pruning becomes `DROP PARTITION` — a catalogue operation, no
million-row DELETE and no VACUUM storm.

Cheap first steps, in order: **cap what `changed` may hold** (62 MB is a copy of
an object, not a record of a change), **add audit retention**, then partition.

⚠️ Contracts are NOT a log — they are the engine's identity map. Sweeping one
makes the next sync re-create its object.

Related: [[slow-instance-was-opcache-not-the-database]] ·
[[rate-limit-starved-shards-were-looping-not-slow]]
