---
name: session-crons-pile-up-across-recoveries
description: "A coordinator's heartbeat cron lives only in its session, so each recovery that recreates it without checking can leave duplicates; on 1 Nov 2026 five heartbeat crons fired together."
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

The screens coordinator's reactivation was a session cron (every 2 or 3 hours). It is session-only and expires after 7 days. After one session restart it was gone and had to be recreated; after another it had survived. Recreating it on every recovery without looking stacked them: on 1 Nov 2026 two heartbeat prompts arrived at once and CronList showed five. Four were deleted and the newest (with the current memory-safe wording) kept.
Old heartbeats also keep stale rules (agent cap 8, load under 40) after the agreement changed; the current agreement wins.
**How to apply:** on every recovery run CronList first; recreate the heartbeat only if none exists, and delete older copies when you change its prompt.

Related: [[hub_agent-orchestration]]
