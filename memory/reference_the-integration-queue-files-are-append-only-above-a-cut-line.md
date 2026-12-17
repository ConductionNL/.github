---
name: the-integration-queue-files-are-append-only-above-a-cut-line
description: "The batch ledgers (round6 INT-NCV/QUEUE.md, R20/INT-PQ.md, R20/INT-DQ-b27.md) work by headings and CUT lines: a head queued below a cut is not in that batch, and lanes that write into or under the CUT line split it or lose their head."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

How the integration lanes cut batches (24t2l..24t2t for nc-vue, pq-b5a..b5k for pipelinq, b55..b62 for dossiq), Oct 2026:
- A section heading (`## 24t2o`, `# b58 candidates`) collects heads until the integrator writes a CUT line naming the PR; the next heading then opens. A line below the CUT is NOT in that batch and a lane may never place one there ("a line never goes below a cut").
- Real failures: five R34-T1 heads were written into the middle of the CUT line (it split in two and none were merged); three heads still said "24t2o" under 24t2p; a dossiq end-of-day head was spliced into the cut line. The integrator repaired and relabelled them.
- Check before queueing: find the newest open heading, not the one in your brief (briefs said 24t2o/b57 when 24t2p/b58 was already open). If your head stacks on another, name the superset head ("take this head, it contains X") and any condition ("needs nc-vue 737f85cff", "land with #5008 first").
- Integrators merge the superset head and skip the heads it contains; a head whose `validate-manifest` fails on the installed nc-vue schema is undone and marked HELD for the release that carries the new keys.
- 25 Oct 2026: heads appended under an already-cut heading (DQ-L10 24t1m/24t1o, DQ-L4 24t1w, DQ-L7) never reached development and kept flagging. After each batch PR, check every own head with `git merge-base --is-ancestor <sha> origin/development`; re-queue misses under the newest heading as a CARRY line.
**Why:** heads queued in the wrong place silently miss a batch and nobody notices until a board still shows the old look.
**How to apply:** read the tail of the ledger first, add one line under the newest open heading, never edit above it, and say in the line what it needs.

Related: [[screens-board-look-round6]] [[a-second-lane-on-the-same-repo-must-read-the-first-lanes-state-before-building]] [[one-batch-per-round-component-first]]
