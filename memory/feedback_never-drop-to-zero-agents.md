---
name: never-drop-to-zero-agents
description: "Ruben (24 Oct) — during a run never let the agent count fall to zero while waiting on a gate (measurement, release, window); make the best call and keep agents working"
metadata:
  node_type: memory
  type: feedback
  hub: hub_agent-orchestration
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-24T16:50:52.517Z
  visibility: public
---

24 Oct, dossiq-to-100% run: twice the session sat with 0–2 agents, first behind a serial chain (batch → npm → :8080 window → baseline), then again when all 10 board lanes finished their pre-measurement work at once. Ruben: "arg now you yet again fell back to zero agents dont do that, just make the best choice and contiue".

**Why:** idle lanes waiting on one gate are where the hours went; a lane building on slightly stale info costs far less than ten idle lanes.

**How to apply:** before a wave of lanes can run dry, already have the next step queued (a step-2 brief, resume messages). When lanes report, resume them the same turn with the next job instead of collecting reports. Don't wait for a central measurement/triage when lanes can measure and triage their own boards. Make the call yourself instead of asking; only true decisions go to Ruben. Related: [[use-more-subagents-to-go-faster]], [[full-focus-dossiq-no-fleet-lanes]].
