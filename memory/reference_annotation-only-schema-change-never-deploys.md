---
name: annotation-only-schema-change-never-deploys
description: A schema change that only adds an x-openregister-* annotation silently never deploys when the deployed version is >= the declared one — schemaContentDiffers() ignores configuration
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-16T08:54:56.193Z
  hub: evergreen-refs
  visibility: public
---

🔴🔥🔥🔥 **AN `x-openregister-*` ANNOTATION CAN BE DECLARED IN THE REPO AND ABSENT FROM THE RUNNING SYSTEM, FOREVER, WITH NO LOG LINE.**

Found 2026-08-16 chasing an openbuild export that sat at `queued` forever.

## The chain, each link measured

1. The enqueue **works** — submitting an export adds `RunExportJob` to `oc_jobs`
   with the right `jobUuid`. (My first hypothesis, "it never enqueues", was
   WRONG — that repro used an invalid payload and proved nothing. ⚠️ check your
   own payload before believing a negative.)
2. `occ background-job:worker --once '<Class>'` runs it, the `oc_jobs` row is
   consumed, **status stays `queued`, and NOTHING is logged.**
3. `RunExportJob::run()` never writes `status` directly — by design it calls
   `transitionJob('start')` (declarative lifecycle, REQ-OBEX-006).
4. The DEPLOYED `exportJob` schema has `configuration: {objectNameField,
   objectDescriptionField}` — **no `x-openregister-lifecycle`** — so
   `TransitionEngine::transition()` is a **silent no-op**.
5. 🔑 **WHY IT CANNOT LAND:** declared version `0.1.0`, deployed `1.0.0`.
   `ImportHandler` skips when `incoming <= existing`, and its escape hatch
   `schemaContentDiffers()` compares **only `properties`, `required`,
   `authorization`** — it **never reads `configuration`**, so a missing
   annotation block is invisible to the very check that exists to catch a stale
   schema.
6. 🔑 **AND THE SKIP SAYS NOTHING.** ⚠️ I first reported "the dropped-key
   warning has no consumer" — **WRONG**, I grepped `takeDroppedKeys` (a stale
   docblock name on the DEPLOYED copy); the real method is
   `consumeDroppedAnnotationKeys()` and SchemaMapper DOES log a warning per
   dropped key. What is silent is the **version-SKIP**: nothing was dropped,
   the schema was simply never touched, so there is nothing to warn about.
   🔑 **grep the METHOD THAT EXISTS, not the one a docblock names.**

## The general rule

**On any schema whose deployed version is ≥ the declared one, a change that
only adds/edits an `x-openregister-*` annotation never deploys, and nothing
says so.** Applies to the whole 23-key `ANNOTATION_VOCABULARY` — `lifecycle`,
`mcp`, `calculations`, `notifications`, `widgets`, `relations`, `archival`, …

⚠️ **How a version drifts AHEAD of the app:** editing the schema once through
the OpenRegister UI bumps it (openbuild's `exportJob` → `1.0.0` against a
declared `0.1.0`). The control case sits in the same app: `applicationVersion`
declares 0.4.0, is deployed 0.4.0, and carries its lifecycle fine.

⚠️ Keys OUTSIDE the vocabulary are dropped by design (typo guard) — openbuild
declares `x-openregister-lifecycle-exception` and `x-openregister-validation`,
neither of which exists. Silent, for the same reason as (6).

## How to check any app

```sh
# declared (repo)          vs   deployed (instance)
#  lib/Settings/*register*.json      /api/schemas?_limit=1000  → .configuration
```
Compare BOTH the version AND whether each declared `x-openregister-*` key is
present in the deployed `configuration`. 🔑 **A green import (`"Configuration
imported successfully"`) does NOT mean your schema changed** — a forced reload
reported success and changed nothing.

⚠️ OR's list API: control params need an **underscore** — `_limit`, not
`limit`. `limit=5` is read as a PROPERTY FILTER and returns `total: 0`, which
reads exactly like "no objects exist". The response's own `hint` field says so.

## ⚠️ A SECOND DEFECT SITS BEHIND IT

With the lifecycle live, the **HTTP** transition works
(`POST /api/objects/{id}/transition`) — but the **background-job** path still
does not. `occ background-job:worker --once '<Class>'` completes `rc=0`
("Running job … RunExportJob"), the object stays `queued`, and **nothing logs**
at loglevel 1. `RunExportJob` has no HTTP session, so `transitionJob()` relies
on `JobOwnerImpersonator`; the objects DO carry `owner: admin`, and
`transitionJob()` logs on every failure path it knows — so the write is being
refused silently somewhere else. Unresolved; separate issue.

Related: [[declared-config-enforced-nowhere]] ·
[[e2e-background-jobs-and-ncselect]] · [[or-gotchas]]
