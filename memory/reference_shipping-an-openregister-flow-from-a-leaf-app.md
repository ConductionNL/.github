---
name: shipping-an-openregister-flow-from-a-leaf-app
description: A flow seeded as a register object returns 201 and can NEVER run; ship it as x-openregister-flows on a schema. Plus the five traps that follow.
metadata:
  node_type: memory
  type: reference
  originSessionId: 741fa9c3-48b2-467d-ab04-59de3374f440
  modified: 2026-09-19T14:57:05.209Z
  hub: or-gotchas
  visibility: public
---

2026-09-19, building pipelinq's enquiry-to-lead conversion. Seven failed runs.

## 🔴 THE BIG ONE: a flow has TWO stores and only one works

`POST /api/objects/flows/flow` returns **201**, the object appears in the API,
and the flow **can never run**. OpenRegister's own
`MigrateRegisterFlowsToTable` says it: *"Every subsystem reads the table;
nothing reads the register... a schedule authored in the register never fires
and never bundles, with no error anywhere — the run history is simply empty,
which reads as a broken scheduler rather than a flow nothing ever saw."*

**And the register's descriptor claims the opposite**, naming an
`OpenRegisterFlowResolver` that exists nowhere in the repository except in
that sentence. I read the descriptor and believed it.

🔑 **A leaf app ships a flow as `x-openregister-flows` on a schema's
`configuration`** (see dq-proposals / dossiq for the shape). The listener
materialises it into `oc_openregister_flows` **on schema save**, deliberately
`enabled = false, owner = NULL`: *"a schema save is not a person volunteering
to run a graph as themselves"*. Adopt (`POST /api/flows/{id}/adopt`) and
enable are two further, separate decisions. An `enabled`/`owner` key in the
declaration is **never read**.

Entry keys: `name, app, description, trigger, triggerRegister, executionMode,
limits, nodes, edges`. No `triggerSchema` — the declaring schema IS the
trigger schema.

## The five traps after that

1. **TWO EXPRESSION LANGUAGES in one node config.** `{{ organisation }}`
   templates resolve against the item's json **directly** (`lookupPath` starts
   its cursor AT the json). `{"var": "json.status"}` JSONLogic uses a SCOPED
   document where `json` is a key. Writing `{{ json.organisation }}` fails with
   *"could not be resolved from the item"*.
2. **`match` takes property/value PAIRS**, `[{"property":"name","value":"..."}]`.
   `onNoMatch` accepts only `error`/`skip` — an upsert already creates.
3. **`ObjectReadNode` stores a LIST** under its `output` key →
   `{{ defaultPipeline.0.id }}`. Written objects expose **`id`**, not `uuid`;
   the item's `@self` carries `id` too.
4. **`FlowRunWorker` executes runs. `FlowScheduleWorker` does not.** I ticked
   the wrong one for an hour.
5. **A published flow cannot be edited in place** (409). Delete and
   re-materialise, or cut a draft version.

## Where the truth actually is

The API surfaces told me almost nothing; the tables told me everything:
`oc_openregister_flow_triggers` (is the index row there, with SLUGS not ids),
and `oc_openregister_flow_runs` — its **`log`** column names the failing step
and its **`items`** column shows the real item shape. Runs 61-62 sat there
`failed` while I was hunting a trigger problem that did not exist.

🔑 **Read `oc_openregister_flow_runs` FIRST.** "It never fired" and "it fired
and failed" look identical from outside.

Related: [[a-guard-with-a-full-test-suite-and-no-call-site]] ·
[[the-instrument-answers-about-something-adjacent]] ·
[[openregister-cannot-scope-which-properties-a-public-create-may-set]]

**Adopting from a leaf app (2026-09-22, dossiq):** dossiq ships `occ dossiq:flows:adopt --user admin` (with `--dry-run`). It sets the owner on every ownerless dossiq flow and leaves them disabled; its `--enable` flag arms ALL of the app's disabled flows at once (17 on :8080, mostly E2E debris), so do not use it to arm one flow. There is no per-flow occ command: arm one flow with OpenRegister's `PUT /api/flows/{uuid}` body `{"enabled":true}`, which is a partial merge (the same `save(['enabled'=>true], uuid)` the adopt command calls). An ownerless flow is never dispatched, so `enabled` alone changes nothing. See [[an-or-flow-switch-node-fires-every-exit]] for what the armed Case behandeling flow then did.
