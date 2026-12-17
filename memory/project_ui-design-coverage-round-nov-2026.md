---
name: ui-design-coverage-round-nov-2026
description: "Ruben's 3-5 Nov 2026 round to draw every visible requirement of dossiq, learniq, portaliq and pipelinq on a /screens board, validate specs and then build (build round 2); decisions 277-349 and where the ledgers live"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- Orders: 3 Nov, design every screen for dossiq, learniq, portaliq, pipelinq in that order until every visible requirement is drawn and every spec names its boards (277 requirement-level, 278/285 lanes 3 then 6, 279 deploy /screens per app, 281 new nc-vue components built and listed as `Components: CnX` in screens.md, 286 school activities staff side to learniq, 287-289 pipelinq kennisbank to xWiki leaf). 4 Nov: "make sure that all the boards, specs etc ... are done with the exception of actually building the code", then "lets build the code".
- Ledgers: `~/memcap-work/build-all/DECISIONS.md` (277-349), `build-openspecs-STATE.md` (resume order), `coverage/ui-design/` (BRIEF.md, `<app>-gaps.md`, `<app>-final-measure.md`, `<app>-undrawn-final.md`, `<app>-board-wins.md` = per-app build queue, `component-mappings-pending.md`, `fleet-component-gaps.md`), `coverage/BUILD-ROUND-2.md`.
- Method: read-only audit per app buckets requirements (screens.md fixes, undrawn per board, backend-only); board lanes claim groups in a shared file; one spec pass applies board-wins; close with regeneration, component check, re-measure, deploy.
- End state 5 Nov: independent measures learniq ~92%, pipelinq ~89%, dossiq ~88%, portaliq ~83%, then closing lanes drew every named miss; `openspec validate --all --strict` 0 in all four; /screens 1,495 boards. nextcloud-vue 22 component PRs promoted to main as 2.175.0. Build round 2 merged pipelinq #3109-#3113, portaliq #1959-#1964, learniq #2060/#2068.
- Overnight decisions to re-check with Ruben: 312, 316, 331, 339.

**Why:** Ruben wants spec and UI design coverage at requirement level, not capability-row level.
**How to apply:** on resume read build-openspecs-STATE.md and the board-wins files first; do not redraw.

Related: [[build-all-programme]], [[board-groups-claimed-are-not-requirements-drawn]], [[the-drawn-boards-are-the-ui-canon]], [[marketplace-not-store]]
