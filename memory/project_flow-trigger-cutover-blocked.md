---
name: flow-trigger-cutover-blocked
description: The flow trigger COLUMNS→NODES cutover SHIPPED as nodes-first with a column fallback; the 4 "unconvertible" flows turned out to be empty scratch — I had judged them by their columns without opening them
metadata:
  node_type: memory
  type: project
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-11T11:22:37.426Z
  hub: hub_programmes
  visibility: public
---

**2026-08-10 — the flow trigger cutover SHIPPED** (openregister `9f7214d39`), as
**nodes-first with a column fallback**. Not blocked after all: the fallback made
it safe to ship without re-authoring anything.

## How it works

- `openregister_flow_triggers` — one row per (flow, event, register, schema),
  indexed `(enabled, event, register, schema_slug)`. This is the MATCHING
  surface; trigger nodes are the AUTHORING surface. Four columns could never
  hold several triggers.
- `FlowTriggerDerivation` (nodes → trigger set) · `FlowTriggerIndex` (writes the
  index, on every `FlowService::save()`/`delete()`) · `BackfillFlowTriggerIndex`
  (repair step).
- `FlowLocator::flowsForTrigger()`: a flow with ANY index row is matched by its
  NODES alone; a flow with no rows falls back to its columns.

🔑🔥 **Both directions are load-bearing.** An unconverted flow must still fire
(that is every flow today) — *including when the index is unreadable mid-upgrade*,
or the engine goes silent and looks like a quiet afternoon. And a CONVERTED flow
must NOT fire from a stale column, or deleting a trigger node never actually
unsubscribes it.

## Measured on the dev instance (not assumed)

- backfill converted **0 of 16** flows — no flow has trigger nodes yet
- resolver output over every (event, register, schema) any flow mentions was
  **byte-identical before and after**
- live end-to-end control: an enabled flow whose columns say `manual` does NOT
  match an object event; given one index row it does; row dropped, it does not

## What still needs a human — NOTHING. Closed 2026-08-11.

The **4 "blocked" flows are abandoned scratch**, not work. Opening them settled
it in one query: all four are named `New flow`, no description, owner `admin`,
created within hours of each other on 2026-08-06 — and each holds **exactly one
node and ZERO edges** (2 × `set-fields`, 2 × `stop`). **None contains a trigger
node**, all four are `enabled=false`, and three never ran. A single orphan node
with no edges cannot do anything.

🔑🔥 **"Needs a human decision" was the wrong frame — I had never looked INSIDE
them.** I read the trigger COLUMNS (`object.updated`, unscoped) and inferred
intent from them, so I carried "4 flows need re-authoring per register/schema
pair" as open work for a day. The columns were a default the UI wrote on
"New flow"; the *body* was empty. **Before scheduling work to convert
something, open it — a scoped question about an empty artefact is still empty.**

They should be deleted rather than converted (awaiting Ruben's go-ahead; the
SELECT-and-eyeball is done). The other 12 convert by simply being re-authored
(8 `manual`, 3 `schedule`, 1 scoped `object.created`).

⚠️🔥 **I first reported 15 as blocked.** `register`/`schema` are MEANINGLESS for a
`manual` or `schedule` trigger, so mapping their empty columns to `*` and calling
that "unscoped" mis-labelled 11 convertible flows as blocked. **Separate the
event KIND before judging its scope.**

⚠️ `FlowMapper::findAll()` does NOT exist — it is `findAllFlows()`.

Related: [[or-flow-parity-programme]]
