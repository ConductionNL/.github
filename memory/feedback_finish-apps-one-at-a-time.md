---
name: finish-apps-one-at-a-time
description: "Ruben (24 Nov 2026): finish apps one at a time, truly finished (built, live-verified, archived, pixel, speed), order thematiq, launchpad, dossiq, pipelinq, portaliq, then shillinq/learniq/planninq; plan in FINISH-ORDER.md on the openregister state branch."
metadata:
  type: feedback
  node_type: memory
  hub: hub_programmes
  visibility: public
---

On 24 Nov 2026 Ruben asked to work the remaining fleet work one app at a time "to make sure apps are really and truly finished". DONE means all five: every openspec change built; verified on a live Nextcloud (Playwright + Newman green); archived; screens match the drawn boards; inside the ADR-124 speed budget. Order: thematiq, launchpad, dossiq, pipelinq, portaliq, then shillinq, learniq, planninq, then the rest. The plan and the DONE list live in `FINISH-ORDER.md` on the `sig-pipeline/state` branch of ConductionNL/openregister; BUILDER-LANE.md points at it.

**Why:** open openspec changes piled up (1,366 across 20 repos on 24 Nov) because "merged" was treated as done while live checks and archiving never happened.
**How to apply:** cloud builders do build + archive + write tests for the FOCUS app; live verification, pixel and speed need a local lane, which marks the app DONE with evidence.

Related: [[speed-is-a-failing-test]] [[local-verify-then-admin-merge]]
