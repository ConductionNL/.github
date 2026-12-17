---
name: a-monitor-that-reports-every-step-burns-the-lanes-context
description: "A lane waiting on its check run with a Monitor that emits a line per step wakes on every line, each wake costing a full turn of context; a wait should emit exactly one event at completion"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

30 Sep 2026: the stackiq lane woke about every two seconds on a monitor reporting each step of its check run; on 1 Oct the thematiq lane did the same. Ruben had asked "dont burn unnesessery tokesn". Both lanes were told to wait on a single completion signal: one `grep -m1` on a DONE line, or `tail --pid`.

**How to apply:** lane briefs say a wait emits one event, at completion. The coordinator checks any lane sending interim notices every few minutes with zero new tool uses.

Related: [[a-lane-that-ends-its-turn-to-wait-is-made-to-hand-back]]
