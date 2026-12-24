---
name: a-routine-session-does-not-resume-after-a-background-job
description: "A cloud routine worker that starts a test run in the background and ends its turn ('I'll pick up when it finishes') never resumes; it sits idle holding its slot and task lease for the full lease time"
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

Found 14 Nov 2026 13:15 UTC: on W5 the booked count stayed flat at ~25 although 8 workers were fired every 30 min. list_runs showed about 6 of 10 runs `worker_status: idle`; their logs end with "The main-branch baseline is still running in the background. I'll pick up when it finishes." A routine session does not get resumed by the background-task notification, so the worker is gone while its worker slot and task lease stay held (360 min).

**How to apply:** cloud worker instructions (WORKER.md RULES) must say FOREGROUND ONLY: no background commands, never end the turn with a task unfinished, long suites in the foreground with the 600000 ms Bash timeout, split by directory if needed. When booked stays flat despite fires, read list_runs for `idle` runs and the tail of one log before anything else.

Related: [[an-account-switch-strands-the-cloud-routine-and-its-worker-slots]] [[hub_agent-orchestration]]
