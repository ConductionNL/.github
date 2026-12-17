---
name: lane-prompts-hand-back-by-draft-flag-not-merge-please
description: "Pool lane prompts hand back via the PR draft flag (draft = not ready, non-draft = ready, merge routines merge it); MERGE PLEASE lines are abolished since 16 Dec 2026. Never copy the hand-back block from an older prompt"
metadata:
  node_type: memory
  type: feedback
  hub: hub_agent-orchestration
  originSessionId: b6a16626-5f87-459f-9f82-22ed7c747339
  modified: 2026-12-17T17:39:47.384Z
  visibility: public
---

Since 16 Dec 2026 (Ruben) a pool lane hands back through the **draft flag**, not a `MERGE PLEASE` line in COORDINATOR-QUEUE.md: open the PR as a draft while unfinished/blocked/needs Ruben, as a normal non-draft PR when ready; the pool merge routines (:13 and :43) merge non-draft feature/* and hotfix/* PRs to main once `bin/no-new-red.sh` passes. A draft that becomes ready gets a `READY <repo>#<n>` line in the queue (cloud sessions cannot un-draft). Canon: `accounts/WORKER.md` on ConductionNL/openregister `sig-pipeline/state`, which also holds: push at milestones only, one PR per repo per run, no `[skip ci]`, no routines.

**Why:** on 17 Dec I wrote lane `docs-portaliq-front` by copying the RULES block of a 14 Dec prompt, so it asked for MERGE PLEASE; Ruben had to point out the method was abolished. The worker followed WORKER.md anyway (portaliq#4673 non-draft, merged the same hour), but the prompt was wrong.

**How to apply:** before writing a lane prompt, read the current `accounts/WORKER.md` and write the hand-back as "open as non-draft PR when ready, draft otherwise"; never reuse the hand-back or RULES block of an older prompt file. See [[coordinator-pool]], [[one-coordinator-account-and-a-worker-pool]].
