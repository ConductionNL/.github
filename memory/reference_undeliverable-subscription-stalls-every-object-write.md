---
name: undeliverable-subscription-stalls-every-object-write
description: "One active event subscription pointing at an unreachable sink serialised EVERY object write on the instance; plus objects live in sharded per-register/schema tables, not oc_openregister_objects"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-11T05:52:51.038Z
  hub: or-gotchas
  visibility: public
---

**2026-08-11 — every object write on the dev instance timed out (60s+), and the cause was one test fixture.**

## The mechanism

A single **active** `event_subscription` (register 65 / schema 217) pointed at
`http://127.0.0.1:9/definitely-unreachable` — port 9 is the discard protocol.
Created 2026-07-27 as `p3-strand-sub-*`, left active.

Every object event enqueued a delivery to it. Every delivery failed. Each failed
attempt **re-saved the subscription object** (`UPDATE … SET _slug, _uri,
_version …`), so 9–10 Postgres backends sat permanently queued on that one
tuple. Because object creation goes through the event machinery, **that queue
serialised every object write on the instance** — including registers with
nothing to do with openconnector.

Measured: **50,485 messages — 25,454 failed, 23,455 pending, 1 delivered ever**,
growing ~47/min. Backends stuck **2h14m**.

## 🔑🔥 The generalisation

**A retry loop against a dead endpoint is not local to its own feature.** It
became a global write lock because the retry path writes a shared row. When
writes stall instance-wide, look for *the hottest row*, not the busiest table.

## Fixing it

1. Delete the fixture subscription (soft-delete is NOT enough — the delivery
   worker re-saved the row and **resurrected it**, clearing `_deleted` and
   flipping `status` back to `active`. Only a hard `DELETE` held).
2. Delete its messages.
3. `pg_terminate_backend` the connections already stuck in the loop — they keep
   going after the data is gone.

Result: lock waiters 10 → **0**, write 60s-timeout → **201 in 638ms**.

## ⚠️🔥 The trap that looks like total failure

**Objects live in per-register/schema SHARD tables** —
`oc_openregister_table_<register>_<schema>`. The legacy shared
`oc_openregister_objects` is **empty (0 rows)** on this instance. A naive
`SELECT count(*) FROM oc_openregister_objects` reads as "nothing was ever
written" and is wrong about everything.

Related: [[or-deleteobject-is-a-soft-delete]] ·
[[oc-sources-are-or-objects-not-a-table]]
