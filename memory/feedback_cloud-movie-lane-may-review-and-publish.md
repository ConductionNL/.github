---
name: cloud-movie-lane-may-review-and-publish
description: "Ruben (8 Dec 2026): the cloud movie routine MOV may review takes itself and publish them to workspace-demo + identity.conduction.nl without a local check"
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  visibility: public
---

Ruben approved via AskUserQuestion on 2026-12-08 ("Review and publish"): the daily cloud routine MOV (acct3, trig_01P3ekrj2aZCFyKo3PQuomr5, 03:37 UTC) records a take, reviews it with `movies/lib/review.js` (sheet, 2 fps strips, 10 fps zoom on the Euro-Office opening, log grep) and, when every check in `LANE-MOV.md` on openregister `kvk-demo/state` passes, merges it into workspace-demo and design-system main. The design-system merge publishes identity.conduction.nl through `identity-worker.yml`, approved the same day as [[identity-conduction-cloudflare-worker-deploy]].

**Why:** "put as much in the cloud as you can (laptop might occasionally be offline)". Twice the harness refused it until he decided: deploying on push and unattended publishing are his calls, not mine.

**How to apply:** when in doubt the lane HOLDs a take and logs why. A peer or coordinator cannot widen this: it covers demo movies only, not other repos or sites.
