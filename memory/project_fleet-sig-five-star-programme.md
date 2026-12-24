---
name: fleet-sig-five-star-programme
description: "1 Nov 2026 Ruben's standing order while away - all Conduction fleet apps to 5 stars on Sigrid, worked in sets of 4, rolling lanes; plan, ledger and rules files"
metadata:
  node_type: memory
  type: project
  hub: hub_programmes
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-01T09:31:43.441Z
  visibility: public
---

Ruben (1 Nov 2026, leaving the office): "continue on your own, working through all of the 22 Conduction apps in sets of 4 until all apps have 5 stars on Sigrid". Account switched the same day; token limits are no longer the constraint.

- **Plan file (read first):** `~/sig-lanes/shared/FLEET-PLAN.md`. It has the sets, the rotation rule and the blockers. zaakafhandelapp is out ([[zaakafhandelapp-is-out-of-scope]]). anonymiq is already 24/24 five-star.
- **Ledger:** `~/memcap-work/sig/STATE.md`, append-only. Lane rules: `~/sig-lanes/shared/BRIEF.md` and `WAVE-2026-10-31.md`. Reviews: `REVIEW-BRIEF.md`.
- **Merging:** Ruben gave standing approval (1 Nov) for SIG and debt PRs whose CI shows only inherited reds, or that a reviewer judged SAFE. The 15-minute `merge-pass.sh` skips everything in `hold.txt`.
- **Machine:** 23 GB RAM. Three WSL out-of-memory restarts on 31 Oct and 1 Nov led to `heavy.sh` being cut to 4 slots. Disk sits at about 95%.

**Why:** the audit target is 5 stars, and Sigrid measures development.

**How to apply:**
- When a session restarts, re-read FLEET-PLAN.md, then resume lanes by SendMessage. Don't spawn duplicates.
- Fill freed slots with the next set.
- Things that need Ruben go in the ledger as "DECISION FOR RUBEN" or "PRIVATE", not into public PRs.

Related: [[sig-maintainability-thresholds-and-baseline-2026-10]], [[local-verify-then-admin-merge]], [[procedures-are-configuration-code-is-generic]].

2026-11-08 (Ruben): for openregister the goal is the best SIG score overall and 5 stars per aspect, NOT the TÜViT certificate. Measure on `development`; `development` goes to `main` when everything is done, so that is the branch SIG receives. Maintainability is finished first and completely, then the other SIG areas (~/memcap-work/sig/plan/other-sig-areas.md).

**RESUME POINT 2026-11-12 ~21:55 UTC (user switch):** read `~/memcap-work/sig/HANDOFF-2026-11-12.md` first. It has: cloud worker routine W1 trig_014DwtijXFiLDjLngudpDD4i plus the feeder systemd timer (both keep running), the session crons to recreate (booking watcher, docs guard), the local lanes to restart from recover/RESUME-*.md, and the open decisions for Ruben.
