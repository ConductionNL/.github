---
name: a-lane-brief-aimed-at-the-wrong-app-measures-nothing-useful
description: "PQ-L3 was briefed to triage pq3 results that actually measured portaliq (Home, Zoeken, Pt* boards); pipelinq had never been measured, so the lane stopped and asked instead of triaging."
metadata:
  type: feedback
  node_type: memory
  hub: hub_gates-measurement-errors
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

28 Oct 2026. pq3 (78 boards, 0 MATCH, 1432 items) had RUN-INFO ":8080 portaliq development 5605a4a7" and no Pq board ids; pipelinq (109 boards, 107 Pq ids) had only PqDashboard measured in pl1 (parked 22 Oct). The lane checked RUN-INFO and the board ids against the brief, told the coordinator, and did a readiness pass (specs, routes, salvage of unmerged round-12 branches) while waiting for the decision.
**Why:** triaging the wrong app's items would have produced fixes for boards nobody looked at.
**How to apply:** a lane that receives a run of results first compares RUN-INFO and the board ids with the app in its brief and reports a mismatch before any triage; a coordinator brief names the app AND the run folder.
