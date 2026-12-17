---
name: a-subagent-hand-back-can-be-sent-only-once
description: "A subagent's hand-back can be sent only once and ends its run, so a brief asking for an INTERIM hand-back after N merges gets none; ask for interim progress in the lane's state file"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

28-29 Sep 2026: at least five fix-wave-2 lanes (leftovers 2, buildiq/keepiq, humaniq/learniq/shillinq, filinq group, openregister A) reported they could not send the briefed INTERIM and wrote it to STATE.md or a side file (e.g. `~/memcap-work/fix2/LANE-FLOP-INTERIM.md`).

**How to apply:** ask for interim progress as a section in the lane's state file, read by the coordinator or a monitor; reserve the hand-back for FINAL.

Related: [[a-helper-spawned-by-a-lane-hands-back-to-the-coordinator]]
