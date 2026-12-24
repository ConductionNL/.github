---
name: flow-sync-node-fans-out-per-item
description: "Chained openconnector.synchronization-run nodes multiply combinatorially — 12 shards became 3,472 runs; put shard nodes in parallel off the trigger"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-13T19:56:05.008Z
  hub: or-gotchas
  visibility: public
---

`openconnector.synchronization-run` runs its synchronization **once per INPUT
item** and emits **one item per synchronised OBJECT**. So chaining sync nodes
multiplies: shard 2 inherits shard 1's objects as input and runs its own query
that many times.

Measured 2026-08-13 on a 12-shard publiccode crawl chained trigger→s0→s1→…→end:
runs went 1 → 19 → 290 → 888 → 1,109 and climbing — **3,472 synchronization runs
for what should have been 12**, at ~415/minute, each writing a
`synchronization_log` object. Only killing the apache worker stopped it.

**Fix: hang every shard node DIRECTLY off the trigger (parallel), not in a
chain.** Each then gets the trigger's single item and runs exactly once —
verified 12 runs, 18s.

⚠️ `maxItems` bounds a node's OUTPUT, not its input count, so nothing warns when
a sync node is handed 1,109 items. The node is behaving as documented; the
topology is the bug.

⚠️ A `sync:true` flow run keeps executing in its apache worker after the HTTP
client disconnects (undici's `headersTimeout` is 300s and `AbortSignal` does not
override it). Killing the client does NOT stop the run — find the worker by CPU
time (`ps -eo pid,etimes,time --sort=-time`; mine had 7m56s against 42s for
every other worker) and `kill -TERM` that one child. Each mod_php worker serves
one request, so this is surgical on a shared box.

Related: [[or-flow-node-traps-that-report-completed]]
