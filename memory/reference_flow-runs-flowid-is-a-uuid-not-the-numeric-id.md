---
name: flow-runs-flowid-is-a-uuid-not-the-numeric-id
description: "oc_openregister_flow_runs.flow_id and flow_state.flow_id hold the flow UUID, not flows.id — joining on the numeric id silently matches NOTHING, and deleting a flow does not cascade its runs"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-11T11:32:54.836Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**`oc_openregister_flow_runs.flow_id` and `oc_openregister_flow_state.flow_id`
hold the flow's UUID string — NOT `oc_openregister_flows.id` (bigint).**

The column is *named* `flow_id` and `flows.id` exists, so the obvious join is the
wrong one:

```sql
-- WRONG: bigint vs varchar. Postgres either errors, or with ::text casts
-- silently matches NOTHING and every row looks like an orphan.
... where f.id::text = r.flow_id::text
-- RIGHT
... where f.uuid = r.flow_id
```

🔑🔥 **This bit me in BOTH directions in one sitting (2026-08-11):**

1. A pre-delete safety check — "do these 4 flows have runs?" — used
   `flow_id in (31,35,25,27)` (the numeric ids) and answered **0**. It could not
   have answered anything else. I deleted on the strength of it and orphaned a
   run.
2. The follow-up orphan sweep used `f.id::text = r.flow_id::text` and reported
   **1155 orphan runs** including rows created minutes earlier by a live,
   healthy scheduled flow. The true count was **493**.

**The same wrong join produced a falsely-clean bill of health AND a falsely
alarming one.** A join across two columns whose types disagree is a check that
cannot fail *and* cannot pass — verify the join returns something on a row you
KNOW matches before trusting a zero.

## Flow deletion does not cascade

`DELETE /api/flows/{uuid}` (`flow#destroy`) removes the flow row and its
`flow_triggers` index rows, but leaves `flow_runs` and `flow_state` behind.
Measured on the dev instance: **493 orphaned runs across 80 deleted flows**,
spanning 2026-07-26 → 2026-08-10, plus 4 orphaned `flow_state` rows. This
long predates my work — it is how the app has always behaved. Whether run
history SHOULD survive its flow is a real question (`flows.retention_days`
suggests runs are meant to be retention-managed), so it is a design decision,
not an obvious bug to patch.

Related: [[flow-trigger-cutover-blocked]] · [[or-gotchas]]
