---
name: oc-sources-are-or-objects-not-a-table
description: "OpenConnector has NO oc_openconnector_* tables — sources are OpenRegister OBJECTS resolved via ObjectService::find(), in register `openconnector` / schema `source` = oc_openregister_table_65_213; and flow state REFUSES a hand-driven node walk"
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-01T10:09:05.701Z
  hub: or-gotchas
  visibility: public
---

2026-08-01. Two things that cost real time in `hydra-flows-first-port`.

## 1. 🔑 OpenConnector sources are OR OBJECTS, not rows in an OC table

`oc_openconnector_sources` does not exist. **No `oc_openconnector_*` table
exists at all.** `SourceCallNode` resolves its source through
`ObjectService::find()`, so sources live in:

    register `openconnector` (id 65) / schema `source` (id 213)
    -> oc_openregister_table_65_213   (_uuid, _name, …)

The working forge source here is **`Hydra forge — GitHub (brokered)`**
`5c5c1ca6-c0f8-4158-a542-3dd072279c68` (verified: brokered
`GET /repos/ConductionNL/hydra/labels` → 200 with real labels). ⚠️ There is also
a non-brokered `Hydra forge — GitHub` that returns `Request not permitted`.

🔥 **I concluded "no forge source is configured" from a query against a table
that does not exist**, and reported the whole remaining task as blocked on it.
That is the THIRD absence claim a wrong lookup manufactured in this one change.
**A missing table looks exactly like a true zero** — same failure as
`count(*)=0` from a query that can't match. Run a positive control first.
See [[spec-wording-a-noop-satisfies]].

## 2. 🔑 Flow state REFUSES a hand-driven node walk

Calling each `IFlowNode::execute()` in graph order (bypassing `FlowEngine`) dies
at the slot claim:

    claim-slot:FAILED(This run has no flow state — flow state needs a
                      flow-scoped run.)

The engine is refusing correctly. **A flow that uses `openregister.flow-state`
cannot be demonstrated by driving its nodes directly** — it must be stored as an
agentflow and run by `FlowEngine`, so slots and locks have a run to hang off.

⚠️ This bounds what every direct-`execute()` proof means: it proves behaviour
that does NOT depend on run state. Fine for `hermiq.workload-step`; not for
anything touching flow state.

Related: [[or-broker-hostlocked-proxy-cannot-be-injected]],
[[or-gotchas]].
