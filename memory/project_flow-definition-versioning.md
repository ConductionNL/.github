---
name: flow-definition-versioning
description: OpenRegister flow definitions are versioned; every run is pinned to the version it started on (ADR-098 Decision 6)
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

# Flow definition versioning (openregister)

**Shipped 2026-08-29.** openregister#3047 (backend + API + e2e) and
nextcloud-vue#846 (editor), released as **@conduction/nextcloud-vue 2.24.0**.

## The defect it removes

`FlowRunAdvancer` re-resolved the flow by id on every pass, so a case parked for
a week on a human step came back to whatever the graph had become. ADR-098
Decision 6 calls this the programme's highest-risk defect and forbids shipping
human task nodes without versioning — **dossiq already ships two**.

## The design, in two layers

- `openregister_flow_defs` — a CONTENT store addressed by the sha256 of the
  canonical graph. An unedited flow stores ONE row no matter how many runs it
  backs. Immutability is structural: "editing" produces a different hash.
- `openregister_flow_versions` — NAMES those graphs. `(flow, version)` unique,
  `draft`/`published`/`deprecated`, **at most one published per flow**, enforced
  in one transaction.

A run records `flow_version`; the graph it walks is a function of that int alone.

## Five things that are easy to get wrong here

1. **Authorization is NOT pinned.** `owner`/`organisation` keep coming from the
   live document so a revoked grant stops the next hop. *Pin the shape of the
   work, never the right to do it.*
2. **`execute()` enforces the pin, not the callers.** Three of its four call
   sites resolved the flow LIVE, so a pinned run reached the engine and walked
   the current graph anyway.
3. **Triggers derive from the PUBLISHED version**, inside `FlowTriggerIndex` —
   so a draft's trigger nodes match nothing by construction. Deriving from the
   head both subscribes the draft AND unsubscribes the live process.
4. **`trigger: 'test'` is the one exemption** — an interactive test run may walk
   a draft, unpinned. Without it, publishing becomes a precondition of testing,
   which is backwards. Every other trigger is refused `no-published-version`.
5. **The editor lock covers four fields only** (`nodes`, `edges`, `limits`,
   `executionMode`) — the same line the server draws. Locking metadata too makes
   a published flow unmanageable; I shipped that bug first and a test caught it.

## The upgrade is half the change

`BackfillFlowVersions` publishes v1 of every existing flow and pins every
still-movable run. **Without it the deploy is a fleet outage** — `queue()`
refuses an unpublished flow and the advancer fails an unpinned run, and nothing
that existed before had either. Idempotent by query; terminal runs keep their
null, because telling a run that finished last year that it executed "version 1"
invents history.

⚠️ On a dev instance every run may already be terminal (measured: 202/202), so
the pinning half of the back-fill runs against nothing and proves nothing —
seed a queued run BEFORE upgrading if you want to observe it.

## Shipped as nine PRs

openregister #3047 #3056 #3070 #3072 #3080 #3083; nextcloud-vue #846 #848 #849
(**2.24.0** on `latest`). 18/18 tasks. Final e2e 24/24 with every invariant
measured: 196 flows = 196 version rows, 0 orphans, 0 unversioned non-drafts.

## Four defects the E2E found that CI and every unit test had passed

1. `findAllFlows()` defaults to **limit 100** — the back-fill versioned 100 of
   219 flows and printed success. The trigger back-fill had it too.
2. Refusals escaped controllers as **500** ("the server is broken") instead of
   409 ("publish this flow first"). Every unit test passed because they assert
   on the EXCEPTION, not the response.
3. The suite leaked ~15 fixture flows per run; the index degrades until the
   list specs time out, so the suite was breaking itself and the failures MOVED.
4. `FlowService::delete()` never cascaded to the new version table — 38 orphans.

## Still open elsewhere

`gate-22`/`53` fail on a manifest the app's own `check:manifest` passes with 0
Ajv errors (gate-vs-schema version mismatch, out of diff scope). `gate-57`'s
last two are false positives — it cannot see `register_shutdown_function([$this,
'x'])`; the real fix belongs in ConductionNL/.github.

See also [[an-inserted-block-orphans-the-docblock-above-it]] and
[[never-predict-the-next-release-number-read-npm]], both learned on this change.

**Shipped flow updates on app upgrade (2026-10-01, openregister#4236):** before this fix a changed `x-openregister-flows` declaration was never republished when the app upgraded. `FlowVersionService::publishShippedUpdate()`, called from the schema import listener, now publishes it as the next version, but only if an import (not a person) published the current version, no draft is open, and the graph actually changed. On a clean install the first import publishes v1 with `publishedBy` null, still disabled and unowned until something adopts it.
