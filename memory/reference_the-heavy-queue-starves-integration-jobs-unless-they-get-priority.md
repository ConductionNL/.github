---
name: the-heavy-queue-starves-integration-jobs-unless-they-get-priority
description: "tools/heavy.sh gave a free build slot to whichever waiter polled first, so release-blocking integration checks waited up to two hours behind lane jobs; a local full Playwright run held the queue for 40 minutes; integrators need priority and library browser suites belong in CI."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Screens round6, 20-22 Oct 2026. Every build and full test suite went through ~/memcap-work/screens/round6/tools/heavy.sh: two slots, limited by memory (23 GB total, about 5 GB free).
- A library batch's local full Playwright run held a slot for about 40 minutes while ten lanes queued behind it. Rule from then: library batches run only the browser tests for what they change locally; CI runs the full browser suite (it is a required check on nc-vue anyway).
- With 14-17 jobs queued, the nc-vue 24f release check and the dossiq :8080 rebuild (`npm ci && npm run build` on the mounted clone) waited 55 minutes to 2 hours, because slots went to whoever checked first.
- Fix: a priority list in heavy.sh; integration jobs (INT-NCV, INT-DQ, gates-full.sh, HEAVY_PRIO=1) take a free slot before lane jobs. A job still waiting holds no slot, so it can be stopped by PID and re-queued under the new rule.
- Do not edit tools/heavy.sh while waiters run: bash reads a script incrementally, so a waiter started before the edit loops on the old code (22 Oct, a job waited two hours beside a free slot). Restart waiters after an edit.
- Jobs a lane queued keep running after it stops and the lane cannot kill them (the classifier denies it); a stale queued `npm ci` can wipe node_modules under the next lane in that checkout, or a queued `npm run dev` can build before the intended `npm ci`. At hand-over list queued PIDs and logs; the coordinator kills stale ones before a new lane starts there.
**How to apply:** when throughput stalls, look at the heavy queue before adding lanes (more build lanes only lengthen it; give new lanes slot-free work like specs, audits, board fixes). Re-queue release-blocking jobs with priority.

Related: [[use-more-subagents-to-go-faster]] [[screens-board-look-round6]] [[lane-clones-share-dependencies-through-deps-sh]] [[a-background-command-dies-at-two-hours-queue-time-included]] [[pkill-by-name-kills-other-sessions-runs]] [[starting-a-dozen-lanes-at-once-crashed-wsl]]
