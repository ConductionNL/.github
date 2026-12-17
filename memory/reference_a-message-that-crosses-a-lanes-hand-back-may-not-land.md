---
name: a-message-that-crosses-a-lanes-hand-back-may-not-land
description: "A SendMessage that arrives while a lane is finishing often resumes it only to re-deliver its old report, so the instruction looks handled but was not acted on; check what the lane did after the resume and resend, stop lanes that keep repeating a final report, and after a session limit check a 'still running' claim against the log's last write."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Seen many times in the dossiq screens rounds, 17-19 Oct 2026 (builders C, F, H, B, COMP).
- **Crossing:** when my instruction reached a lane just as it handed back, the lane woke, re-sent its earlier report (sometimes with a small correction) and stopped. The instruction (gating change, build order, new assignment) had not been acted on. Every time, reading the lane's latest output and resending fixed it.
- **Repeats:** finished lanes kept waking on old timers and re-sending the same final report three or more times. Stopping the lane (it can be resumed) ended the noise.
- **Dead log after a session limit:** builder B reported its full PHP check as "still running" the next morning; its log had stopped at 17:57 the previous evening when the session limit cut it off, and no result was ever produced. The monitor waiting on that log would never fire.
- **Mount collisions:** 14-18 Oct the coordinator acted in a lane's mount after its report while the lane, woken by the coordinator's "merged" message, did the same; the two installs collided. The mount stays the lane's until its final report (check ListAgents). Brief lanes to wait for the merge message before putting a mount back on development, then rebuild.
- **Duplicates (1-5 Nov):** lanes waiting on their own background run re-sent the same report up to five times; each reply resumes the lane and triggers another copy. A duplicate needs no reply or narration; brief: no interim reports, one short final report.
**How to apply:** after sending an instruction, confirm from the lane's next output that it acted on it, not just replied; after any session limit or restart, check each "still running" job's log mtime or PID before waiting on it.

Related: [[a-helper-spawned-by-a-lane-hands-back-to-the-coordinator]] [[a-lane-notification-saying-no-live-children-does-not-mean-its-helpers-are-dead]] [[a-routine-session-does-not-resume-after-a-background-job]] [[two-agents-in-one-checkout-corrupt-each-others-runs]] [[a-lane-that-ends-its-turn-to-wait-is-made-to-hand-back]] [[keep-six-screens-subagents-running]]
