---
name: builder-e2e-green-is-not-engine-green
description: "12/12 flow-builder e2e passed while the flow ENGINE was dead — openregister's vendor/ was empty, so every run failed; a canvas suite never executes a flow"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-11T14:43:30.462Z
  hub: hub_gates-tests-e2e-and-coverage
  visibility: public
---

**2026-08-11 — I reported "engine verified green (12/12 flow e2e)". The engine
was dead at that moment.** Ruben asked "how did you test the engine?" and the
honest answer collapsed the claim.

`tests/e2e/flow-builder-dialect.spec.ts` asserts the **builder UI**: ports are
dots not bars, a branch port carries its branch into the connection, the sidebar
closes, the canvas zooms, `/graphs` still routes, the list reads the native flow
store. **Not one of its 12 tests executes a flow.** It can be 12/12 green while
no flow on the instance can run at all — which is exactly what happened.

## What was actually wrong

`openregister/vendor/` was **completely empty (0 entries)**, owned by
`www-data`, mtime 10:14 that morning — something inside the container wiped it.
`composer.lock` was intact (173 packages). Every flow run died with:

```
Interface "Symfony\Component\Workflow\MarkingStore\MarkingStoreInterface" not found
```

**24 runs failed over a ~100-minute outage** (10:14 → 11:53) and nothing
surfaced it: no gate, no test, no alert. Only running a flow found it.

Repair: the empty dir is `www-data`-owned so the host user cannot write into it,
and the container has **no composer**. `docker exec -u root nextcloud rm -rf
.../vendor`, then `composer install` on the host (the container only needs to
READ vendor).

⚠️ A worker process started BEFORE the fix keeps failing after it — its
autoloader state is already poisoned. Verify with a **fresh** run AND a fresh
worker, or you will read a stale failure as "the fix didn't work".

## The test that actually proves the engine

Run a flow end-to-end and count objects on both sides:

```
trigger1   openregister.trigger-manual   completed  in=1  out=1    27ms
call1      openconnector.source-call     completed  in=1  out=1  2651ms   HTTP 200
explode1   openregister.explode          completed  in=1  out=10    0ms
write1     openregister.object-write     completed  in=10 out=10 1478ms
end1       openregister.end              stopped
```

objects **20 → 30**, real rows in `oc_openregister_table_4562_8759`. `stopped`
is the SUCCESS terminal state (the End node halts the token), not a failure.

🔑🔥 **Name the layer the evidence covers.** "e2e passed" is not a claim about
the engine, the API, or the data — only about what the spec actually drove. When
asked to verify X, run something that FAILS if X is broken.

## Closed 2026-08-11 — the gap now has tests

- **API**: `openregister/tests/newman/openregister-flow-engine.postman_collection.json`
  — 8 flows created, RUN and asserted on what they CHANGED (76/76). Generated
  from `flow-engine-definitions.mjs`; runner `tests/newman/run-flow-engine.sh`
  also does a before/after row count so an incomplete teardown fails the run.
- **UI**: `hermiq/tests/e2e/flow-execution.spec.ts` — press Run in the canvas,
  assert objects appear.

🔑 **`sync: true` on `POST /api/flows/{id}/run`** made both possible: the run
executes inline and the response IS the finished run. Async needs a worker, and
every dev stack has `backgroundjobs_mode=cron` with nothing calling cron.php —
so the old queue-and-poll harness failed against a HEALTHY engine, the most
misleading result a test can give. `FlowRunAdvancer` is shared by the worker and
the sync path so they cannot drift.

⚠️ Two test-side traps met on the way, both of which read as product bugs:
the Run button lives on the sidebar's **"Flow" tab** (not in the DOM until the
tab is selected), and a sync run is written `running` and only settles when the
POST returns — so poll for a TERMINAL status, not for a run to merely exist.

Related: [[api-green-is-not-ui-green]] ·
[[flow-runs-flowid-is-a-uuid-not-the-numeric-id]] · [[ops-incidents]]
