---
name: route-messages-to-lanes-by-a-written-agent-id-map
description: "With about 15 lanes running I sent three decision messages to the wrong agents by mixing up their opaque IDs (10 Oct 2026); keep a lane-name to agent-ID map in the ledger and route by it"
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Decision 186 went to R2 instead of R3; decision 189 to L4 instead of the buildiq lane; "Leave DMN to R3" to the dossiq decision-179 lane instead of L6. None acted on the wrong message; they were told to ignore it and the messages were resent. The same day a wind-down later went to an old lane of the same app instead of the current one.

**Why:** agent IDs are opaque hex strings, so routing from memory fails at scale.
**How to apply:** write the lane-name to agent-ID map for each round into the ledger and route every SendMessage by it.

Related: [[a-message-that-crosses-a-lanes-hand-back-may-not-land]]
