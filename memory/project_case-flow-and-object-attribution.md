---
name: case-flow-and-object-attribution
description: "The dossiq case flow with human steps, and OpenRegister's run/node/step attribution on every audit row — what shipped 2026-08-28 and what is still owed"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Shipped 2026-08-28 across three repos. Started from "make dossiq flow an actual
case flow, and track which objects are touched by which run/node".

## What landed

| Repo | PR | What |
|---|---|---|
| nextcloud-vue | #834 ✅ merged | "Objects touched" under each step in `CnFlowSidebar`; `loadRunObjects()` on `useFlowStore` |
| openregister | #2979 + #3005 + #3007 ✅ merged | Ambient run/node/step attribution on every audit row; `GET /api/flow-runs/{uuid}/objects`; audit chain seed **v1 → v2**; an imported flow gets an `organisation` |
| dossiq | #1424 + #1434 ✅ merged | `Case behandeling` flow (18 nodes) declared as `x-openregister-flows` on the `case` schema; the seeder that imports it |

## The three design facts worth not rediscovering

🔑 **`createTask` + `await-signal` CANNOT compose into a human step.** A run holds
one awaiting slot PER NODE, so whatever resumes it must name the node — and
createTask runs BEFORE the await node, so it cannot know which node the task will
block. Hence `dossiq.askPerson`: the node that suspends is the node that creates
the task, stamping it with its own run and id.

🔑 **A shipped flow cannot carry a statusType uuid** — they are minted per
installation. Hence `dossiq.setStatus`, which resolves a status by NAME within
the case's own type via [[StatusTypeLookup]] and FAILS when it does not resolve.
The flow's status names and `case_flow_seed_data.json` are a contract made of
strings; a test asserts they still agree.

🔑 **Step numbers are `base + index-in-log`, never a dispatch counter.** A PINNED
step logs an entry without ever reaching the dispatcher, so a counter
desynchronises from the `FlowRunStep` rows the attribution must line up with.
`FlowStepHistory` owns both halves so they cannot drift.

## 🔴 Still owed

- ~~nc-vue is merged but NOT released.~~ ✅ **`@conduction/nextcloud-vue@2.22.0`
  published to npm `latest` 2026-08-29** (#837 development→beta, #838 beta→main).
  Verified by unpacking the tarball, not by the workflow's green: `loadRunObjects`
  and `runObjects` are present in both the ESM and CJS builds.
  🔴 **Still owed: openregister's `package-lock.json` is pinned at 2.21.0.** The
  range `^2.21.0` admits 2.22.0, but the lockfile decides — the panel reaches
  nobody until that bump lands.
- ~~The e2e has never been executed.~~ **RUN 2026-08-28 on an ISOLATED stack** —
  `docker compose -p e2e` at `~/e2e-stack`, ports 8099/55432, mounting only the two
  worktrees, so the main checkout's uncommitted work stayed untouched. Result
  **6 passed / 1 skipped / 0 failed**; the skip is "a run reports the objects it
  touched", correct because a shipped flow is INERT until adopted.
- **The audit re-seal is ONE-WAY.** Reverting the code does not restore v1 hashes.
  A DB backup before this reaches a real instance is a requirement, not boilerplate.
- ADR-098's task entity/inbox is still not built; dossiq tasks stay app-local.

## Verified in CI, 2026-08-28

`development` green on both repos; the case-flow e2e **passes in the CI
environment** (137 passed / 0 failed), not just locally.

🔑 **The organisation fix took TWO attempts, and the first one only worked on my
machine** → [[a-verification-environment-richer-than-production]]. A schema
import has NO USER SESSION, so `getActiveOrganisation()` is null there;
`getOrganisationForNewEntity()` is the call that falls back to the default.

⚠️ **`cases-crud.spec.ts › editing a case persists the change` is FLAKY** — a 15s
timeout waiting on a UI edit to persist. Failed once, passed on re-run over
identical code. Do not read it as a regression without re-running first.
