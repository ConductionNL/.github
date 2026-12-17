---
name: new-tenant-filter-needs-an-index-and-a-reaper
description: "Adding an organisation filter to a big append-only table cost 48,048 rows scanned per request; and a status nothing read (`running`) hid 68 permanently-stuck rows"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-07-30T18:35:58.562Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Two defects from adding `GET /api/flow-runs/active` (OR PR #2204/#2205), both of
the same shape: **a column nobody had ever filtered on, and a status nobody had
ever read.**

**1. A new WHERE on an unindexed column, behind `ORDER BY id DESC LIMIT n`.**
`organisation = ? AND status IN (...)` had indexes for `status` but none for
`organisation`, so the planner chose a **backwards primary-key walk** — it looks
cheap under `ORDER BY id DESC LIMIT 10`:

```
Index Scan Backward using ..._pkey  (actual time=1.157..293.639 rows=1)
  Rows Removed by Filter: 48048          ← 48k rows read to return 1
```

294ms in postgres, **~21s over HTTP**, growing with the table — on a surface a
widget POLLS every 15s. Index `(organisation, status, id)` → **1.15ms**, 1 row
read. 🔑 `ORDER BY <pk> DESC LIMIT n` makes a missing index invisible to EXPLAIN's
*cost* while `Rows Removed by Filter` screams; always read that line.
🔑 A new tenant filter on an append-only table is an index change, not a WHERE clause.

**2. A status nothing read hid permanently-stuck rows.** `execute()` sets
`running` and clears it on return; a pass that DIES (fatal/timeout/OOM/restart)
never clears it, and `catch (Throwable)` cannot help — the process is gone. The
row is then **unreachable**: the worker reads only `queued` + due `suspended`.
68 such rows existed, oldest 2 days. Invisible until a widget showed live runs.

Reaper: fail (never requeue — the dead pass may already have written an object /
sent a mail / called a webhook), configurable window (`flow_run_stale_minutes`,
default 15, `0` off), and reap FIRST in the pass so it cannot eat its own fresh
rows. Live: 43 → 0 in three passes.

🔑 **Before shipping a read of a status, ask what writes it and what clears it.**
An unread status accumulates junk silently; the first UI over it inherits the mess.

Also fixed here: `FlowRun.organisation` had existed since the table was created
and **nothing ever wrote to it** — see [[spec-wording-a-noop-satisfies]]
for the same class of always-null field.
