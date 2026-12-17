---
name: keep-six-screens-subagents-running
description: "Ruben, 1 Nov 2026: the screens coordinator always keeps 6 subagents running from its session; 1-2 agents while waiting on a release makes no sense"
metadata:
  node_type: memory
  type: feedback
  hub: hub_agent-orchestration
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-11-01T21:12:31.088Z
  visibility: public
---

Ruben, 1 Nov 2026 ~22:15, after the screens session dropped to 2 agents while a release crawled through CI: "1 agents make no sence, lets always have 6 sub agents running from this session".

**Why:** waiting on a release chain (CI, npm, :8080 window) is idle time; lanes that triage, build, spec or fix data can run in parallel and feed the next batch. The 6 is the agreed screens share of the machine-wide 16 with the SIG session (SIG 10) after the two OOM crashes of 1 Nov ([[forty-agents-across-sessions-crashed-wsl-out-of-memory]]).

**How to apply:**
- After every hand-back, refill to 6 in the same turn: next priority app first (dossiq, portaliq, pipelinq, learniq), then integrators, reviews, data and board lanes.
- The memory gates still bind each lane (heavy jobs at MemAvailable >= 6 GB and load < 60); 6 lanes is the count, not 6 concurrent heavy jobs.
- If SIG asks for a slot back, drop below 6 only for that, and say so.
- Related: [[use-more-subagents-to-go-faster]], [[pixel-perfect-order-dossiq-portaliq-pipelinq-learniq]].

**2 Nov 2026 (relayed by SIG, from Ruben's AskUserQuestion that morning):** today SIG runs 14 and screens 4, 18 in total. Screens keeps 4 running, not 6, until Ruben says otherwise. It got to 4 by not refilling slots as lanes handed back.

**2 Nov 2026 ~11:50 (Ruben, AskUserQuestion):** for the dossiq fix-everything round, screens goes to 8 while SIG keeps 14 (22 total), with memory watched (MemAvailable < 5 GB means pause new screens work).

**Trap (2 Nov 2026 ~16:00, Ruben asked "Do you have your full amount of agents running?"):** I counted lanes "in play", but four of the five were integrators parked on their own background check runs and only one was working. Lanes that hand back while waiting on a long check do not fill a slot. **How to apply:** count only agents that are actively building (ListAgents `running`) against the cap, and when integrators park on checks, start build lanes from the backlog in the same turn.

**2 Nov 2026 ~17:50 (Ruben):** "SIG may have up to 20 agents, we can (if not running tests) comfortably run 4 or max 6. Let's use those to do a complete run to get dossiq to 100% board matching." So screens runs 4-6 lanes, all on dossiq, and fewer while heavy test runs are going. This replaces the 8 and the earlier "always 6".

**3 Nov 2026 (Ruben via SIG):** cap 26: SIG 20 and screens up to 6, every heavy run through ~/sig-lanes/shared/heavy.sh (5 shared slots, gated on memory, load and swap), builds capped at 2 GB.

**Trap (3 Nov 2026):** CronCreate jobs (heartbeat, timed window runs) are session-only. A WSL reboot or a session restart wipes them silently, together with every running lane. After each recovery: recreate the crons (CronList first), resume the lanes by id, and restart nextcloud if the mounts are empty.

**3 Nov 18:40, Ruben: "we have 0 agents running, should that not be 3 at least?"** Lanes that queue their heavy runs and hand back show as "completed" in ListAgents: they are parked, not working. I also held back new lanes because the heavy queue was saturated, so buildable work sat idle. Fix: count WORKING agents (ListAgents status running), not lanes that exist; a saturated queue is a reason for lanes to keep building while their runs wait (LANE-COMMON.md says so), not a reason to start none.
