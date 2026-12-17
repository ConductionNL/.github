---
name: a-markdown-test-queue-with-a-dead-start-line-blocks-every-lane
description: "In build round 2 (4-5 Nov 2026) lanes took turns through a markdown test-queue file; any start line without an end line blocked the rest and lane after lane ran out of budget; gate heavy runs on measured memory and load instead"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

`coverage/build/test-queue.md`: pipelinq logged `start 19:34`; portaliq, dossiq and learniq all waited and handed back with no exit codes. Later a dossiq entry from 20:24 stayed "open" with nothing running and blocked three more lanes. Decision 346 let two runs overlap; decision 349 retired the queue: a full run now needs at least 8 GB free memory and load under 40.

**How to apply:** never use an append-only file as a lock; gate heavy runs on measured memory and load, or a lock tied to a live PID, and tell test lanes to keep waiting instead of handing back.

Related: [[a-background-command-dies-at-two-hours-queue-time-included]]
