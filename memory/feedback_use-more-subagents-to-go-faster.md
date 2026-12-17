---
name: use-more-subagents-to-go-faster
description: Ruben (08 Oct) wants more parallel subagents to speed work up; the old cap of 4 is lifted when he asks for speed
metadata:
  node_type: memory
  type: feedback
  hub: hub_agent-orchestration
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-29T07:24:24.841Z
  visibility: public
---

Ruben, 2026-10-08, while getting every repo's `development` green: "kan je versnellen als je meer sub agents
gaat gebruiken?" then "use more sub agents as soon as you can". I ran 8 lanes at once (one per repo, plus a
build lane).

**Why:** a serial measurement over 7 repos timed out at 600 s while lanes could each measure their own repo.
**How to apply:** when work splits per repo, fan out one lane per repo instead of measuring centrally first;
let each lane measure its own state. Keep the rate-limit guard from [[a-rate-limit-kills-subagents-mid-task]]:
commit and push after every fix, one clone per lane.

Datapoint (c16bbb9a, 2026-09-28): Ruben first said "lets round down the agents so that we can pause the session, we are burning tokens too fast" (paused, resumed at 3), then the same day "4 agents is low, are you nearly done or do you need to spin up more agents?" (went to 6). The token caution was temporary; do not carry a low cap forward once the limit situation changes. He asked again about 2026-10-08 ("kan je versnellen als je meer sub agent gaat gebruiken?").

**20 Oct 2026 (screens r20):** Ruben asked twice in one session "are we running everything we can?" / "can we use more than 4 sub agents, and keep focus on dossiq?". Relay finished lanes' follow-ups immediately instead of letting them idle, and keep 10-15 lanes running. The real limit was DISK (~4 GB free), not agent count: share node_modules via hard links (`cp -al` from a reference install in ~/memcap-work/screens/round6/REF/) instead of an `npm ci` per lane. Focus stays on the app Ruben names; side apps (portaliq, decidiq) get no new lanes when he says "focus".

**21 Oct 2026 (again):** "make sure to always continue, we have 10+ lanes those should always be full, dossiq should have priority." Ruben saw zero agents running after a wave of hand-backs. **How to apply:** the moment a lane hands back, start its follow-up or a new lane in the SAME turn; never end a turn with fewer than 10 lanes running while work remains. Keep a queue of next lanes in STATE.md so refilling is instant. dossiq lanes first, then the app order Ruben set (portaliq, pipelinq, learniq, shillinq, rest).

**21 Oct 2026 afternoon (counter-rule, newest wins):** after about 3 hours with roughly 30 Opus lanes, every lane hit the session limit at once. Ruben: "we are going through tokens a bit too quick, wind down the agents ... then focus on finishing dossiq." **How to apply:** the many-lanes rule is bounded by token budget. When Ruben says focus, run only the lanes for that app, about 3 to 6, sized to the 2-slot heavy queue, and ask before scaling back up.

**21 Oct 2026 13:50 (the current number):** Ruben: "let's not make it as wild as the 30 agents we had earlier. But we should be able to run 10 agents comfortably." **How to apply:** a standing cap of 10 subagents in total; refill up to 10, never beyond, unless Ruben says otherwise.

**21 Oct 2026 ~15:30:** asked "is 6 agents the best we can do?" on dossiq, Ruben chose to RAISE THE CAP TO 14 (keep the other-app lanes finishing, add 4 dossiq lanes). Current standing cap: 14.

**21 Oct 2026 ~17:00 (hard rule):** "we should never be down to zero sub agents, we should always have 10 agents running ... start new lanes when old ones report in." Focus stays dossiq; when there is no sensible dossiq work left, move to the next app (portaliq, pipelinq, learniq, shillinq, ...). **How to apply:** in the SAME turn a lane hands back, resume it with its next item or start the next lane; never end a turn below 10 running. Questions for Ruben go out via AskUserQuestion WHILE lanes keep running, never instead of refilling.

**21 Oct 2026 late (counting error):** Ruben: "you are now running 2 agents but i asked for 10". I had counted lanes whose notification said "waiting on its own background work" as running. They are NOT: ListAgents shows them `completed`, and they only wake if their background job reports back to them, which often does not happen after a hand-back. **How to apply:** count ONLY ListAgents rows with `running`. Check ListAgents after every batch of hand-backs, and resume every `completed` lane with concrete work in the same turn. Tell lanes to wait INSIDE their run with a background `until` loop instead of handing back while a gate runs.

**29 Oct 2026 ~03:00 (it happened again):** Ruben: "how did we end up with 0 agents when the goal was twenty, i cant beleave all lanes where blocked". They weren't blocked. Two causes: (1) I spawned only reactively, a few lanes at a time, and merged each hand-back without refilling its slot; (2) I gated the next measurement round on "every batch released and on :8080", and measurement is what generates new work, so the known work drained to zero. **How to apply:** start the measurement lanes as soon as the window starts, with an instruction to wait for its REFRESH marker (they read the previous verdicts while waiting). Never let "waiting for npm or a window" mean idle lanes. After every hand-back batch, count `running` in ListAgents and top up to the cap in the same turn.

- 22 Oct: Ruben raised the cap to 20 sub-agents ("Its okey to run upto 20 sub agents"), with full focus on dossiq.

Datapoints 14 to 16 Oct 2026 (Zuiddrecht): Ruben paused again on 14 Oct ("we are burning to much tokens again, lets pause here en put everything to development"), then on 15 Oct said "use as many sub agents as you need" and on 16 Oct asked twice whether more agents would speed things up. With 4 to 6 lanes each running a full `check:strict`, load average sat at 19 to 48 and C: at 23 GB free; more lanes made every lane slower and risk a WSL crash. Answer with the real bottleneck (machine load, disk, human steps like DNS or platform review) instead of launching more lanes.

**29 Oct 2026 14:20 (correction to the rule above):** a lane cannot wait for a window. The block-polling hook refuses its until/sleep loops, a Monitor lasts at most 30 minutes, and the harness makes it hand back. All three r36 lanes prepared and then handed back within 4 minutes. **How to apply:** spawn measurement lanes early to PREPARE (specs, run script, baseline), keep the wait in the coordinator (one Monitor on the marker, re-armed), and resume the lanes with "run now" when the marker lands. Keep a WAKE-AFTER-<window>.md with each lane id and its ready script.

**1 Nov 2026, 22:10 (SIG programme):** "0 agents make no sense, let's always have 10 sub-agents running from this session." After the 5-hour API limit stopped every lane, Ruben asked for a standing floor of 10. Refill a slot as soon as a lane hands back or stops, and resume a limit-stopped lane with SendMessage as soon as the limit resets. The 16-agent machine total shared with the screens session still applies (SIG 10, screens 6).

- 3 Nov 2026: cap raised to **26 total** (SIG 20 + screens up to 6); the limit is the shared heavy.sh test queue (5 slots), not agent count.

- Earlier instance, about 9 Sep 2026 (dossiq round 2): "why are we waiting? you should be using sub agents (up to 10) and continue working." I had been idling at a self-imposed cap of 4 while waiting on CI.

**13 Dec 2026 (Ruben):** the 20-agent cap is for LOCAL agents (laptop load). Cloud lanes may go above it: approved one coverage lane per fleet app (20) on top of the perf and coordinator lanes.
