---
name: one-flow-system-two-stores
description: "OpenRegister's Flow ENTITY is what the engine executes; the hermiq agentflow OBJECT store mirrors it and drifts silently — plus the Flow entity has no slug"
metadata:
  node_type: memory
  type: reference
  hub: evergreen-refs
  visibility: public
---

🔴🔥🔥 **TWO STORES HOLD FLOW DEFINITIONS AND THEY DRIFT.** OpenRegister's
**`Flow` ENTITY** (`FlowMapper`) is what the engine executes. The hermiq
register also holds `agentflow` **OBJECTS** (register 2428 / schema 5020) that
mirror *some* definitions.

Measured 2026-08-15: **86 `Flow` entities vs 14 agentflow objects** on one dev
instance. I seeded a 74-node definition into the OBJECT and the engine went on
executing the previous 72-node graph — run log showed the old node set, register
UI showed the new one, **no error anywhere**. Seeding the entity fixed it
instantly.

🔑 **Anything that reads or writes a flow must address the ENTITY.** A consumer
resolving the object produces a graph that is not the one that runs, and every
check short of *executing* it passes.

## The entity has NO slug
`Flow` carries `uuid, name, app, enabled, trigger, triggerRegister,
triggerSchema, cron, executionMode, nodes, edges, annotations, limits`.
`FlowMapper` offers `findByUuid()` and **no slug lookup**. It extends `QBMapper`,
so the write surface is `insert()`/`update()` over an entity — there is **no
`createFromArray()`** (I called one that doesn't exist).

⇒ Bind a flow by **UUID**, not slug and not the numeric `id`. A uuid is globally
unique and survives an export *provided the importing side seeds the same uuid
rather than minting one* — minting orphans every binding while every file still
looks correct.

## ADR-065 is the governing decision
OpenRegister is the **only** home for a flow engine; no leaf app grows a second.
A flow that calls an agent is an **ordinary** OpenRegister flow whose nodes are
agentic types hermiq contributes to the registry (`hermiq.workload-step`,
`hermiq.workload-collect`). There is no "hermiq flow" and no `agentFlows`
binding — ADR-065 exists because "flow" meant five things across the fleet and
that overlap "already produced one dead feature and one silent data-loss bug".

Consolidating the object mirror away is a separate data migration, not yet done.
