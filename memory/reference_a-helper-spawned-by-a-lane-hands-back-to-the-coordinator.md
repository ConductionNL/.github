---
name: a-helper-spawned-by-a-lane-hands-back-to-the-coordinator
description: Background helpers a lane spawns report to the MAIN session, not to the lane; the lane ends its turn "waiting" and never sees the hand-back unless the coordinator relays it. The session also caps at 30 concurrent subagents.
metadata:
  type: reference
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

8-9 Oct 2026, screens round (20 lanes, each allowed 1-3 board-drawing helpers). Observed every time:

- A helper's SubagentHandback arrived in the coordinator's conversation, not the lane's. The lane had already ended its turn ("waiting for helpers"), so it sat idle until the coordinator sent it the helper's result (sizes, board names, odd cases). larpinq, planninq, humaniq, stackiq, learniq and launchpad all stalled this way.
- The lane's own task notification says "stopped with background work still running" and may report again later, but in practice it only moved when messaged.
- The session caps at 30 concurrent subagents ("Concurrent subagent limit reached (30). Do not retry"): lanes launched after the cap drew all boards themselves.

🔑 When fanning out lanes-with-helpers: relay every helper hand-back to its lane at once (SendMessage to the lane id, paste the facts), or tell the lane to check the helpers' pushed branches instead of waiting. A helper that pushed its branch is done enough to merge.
🔑 Count agents before raising helper limits: lanes + helpers must stay under 30.

Related: [[a-lane-notification-saying-no-live-children-does-not-mean-its-helpers-are-dead]], [[use-more-subagents-to-go-faster]].

**Same failure with a lane's own background Bash jobs (12 Nov 2026):** three lanes ran `check:strict` or generators with `run_in_background` and ended their turn "waiting on <id>". No wake-up ever reached them; they sat idle 2+ hours and the agent count read 0 while the coordinator waited for hand-backs. Fix: in every brief, "run long commands in the foreground with a timeout; never end a turn waiting on a background job". When a lane's last message is "waiting on …" and it shows completed, resume it with SendMessage at once.

- 2026-11-23 harvest (session e7f5038b, 8 Oct 2026 evening): with nine Opus lanes plus their helper lanes running, the API stopped answering for 10 to 13 minutes at a time and seven agents dropped in two hours ("No response from API"), none on their own work. Resuming each from its transcript worked (work on disk survived), but helper lanes that died took their briefed boards with them: pipelinq lost 14 briefed boards that existed only in dead helpers. What held: resume at most three at a time, keep the round at about four agents, and tell resumed lanes to spawn no helpers, so one Opus agent builds its whole list itself and an API drop cannot orphan work.

**16-17 Oct 2026 sequel (screens round 12):** the pipelinq live lane's reviewer helpers kept handing back to the coordinator, and once the report text did not come through at all, so the builders waited on verdicts nobody relayed. Fix that held: every helper's LAST step writes its verdicts to a file in the lane folder, and the lane reads that file instead of waiting for a hand-back. Builders also kept routing messages to each other through the coordinator; a lane directory `~/memcap-work/screens/round6/LANES.md` (each lane's agent id/name and what it owns), referenced from the build brief, let them message each other directly.
