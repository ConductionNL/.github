---
name: resolve-every-flag-before-measuring
description: "Ruben (26 Oct): before re-measuring boards, every flag from the last measurement must be resolved and live; a measurement should give zero feedback. Below 50 flags = nearing done; then move to the next app (pipelinq) with the same plan"
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

26 Oct, dossiq-to-zero run (r31: ~237 flags, 25/73 boards clean). Ruben: "let's make sure that everything we found is actually resolved so that we have a chance at 0 next round (and preferably end below 50). Once we go below 50, look up the last measurement on pipelinq and do the same plan... doing fix rounds before measuring and aiming at the measuring providing 0 feedback (so always solve everything before measuring again)."

**Why:** lanes kept leaving items "open, claimed", "re-read next round", or "may remain", so every measurement re-reported known flags and burned a round.

**How to apply:** extends [[fix-deploy-then-measure-rounds]]. Before calling a measurement, each lane audits its last triage. Every flag must be landed on :8080 (code), merged (board), seeded (data), or fixed in the tool; nothing may be deferred to "next round". Also verify the integrators actually landed every queued head (things fall out of batches: a head queued under b42 that no batch took). Threshold: below 50 flags app-wide = nearing completion. Then start the next app (pipelinq after dossiq) with the same plan, starting from its last measurement.

**Also (Ruben 26 Oct):** after every measurement round, refresh the stats on identity.conduction.nl/screens (design-system `scripts/screens/build_status.py` → `preview/screens/build-status.json`, with the lanes' per-board runs collected into one `COMPDIFF/runs/<run>`), so he can see per screen what trouble is left. It went stale from r24 to r31 because lanes measured into their own dirs and nobody fed them back.

**26-27 Oct additions:** "zero" means the strict compdiff verdict MATCH (verdict.mjs), not "no flagged component": r31's 25 "clean" boards still had 183 strict items (1,131 strict vs ~237 flagged). Ruben then asked "Can we do a first round of pipelinq in parallel?" (26 Oct), which overrides "pipelinq only after dossiq is below 50", and "maximum agents set on dossiq, that has prio. Then we can use the remaining agents on pipelinq" (27 Oct): 16 of 20 slots on dossiq, 4 on pipelinq; idle dossiq lanes waiting on a release take pipelinq items in their speciality. The /screens stats refresh is a design-system PR (BOARD-SYNC runs collect_lane_runs.py + build_status.py); merging it auto-deploys identity.conduction.nl and needs no extra OK.
