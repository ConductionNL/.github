---
name: fix-deploy-then-measure-rounds
description: "Ruben (25 Oct) — board-matching runs go in rounds: fix everything, merge and deploy it all to development and :8080, THEN measure once; never measure while fixes are still queued"
metadata:
  node_type: memory
  type: feedback
  hub: hub_agent-orchestration
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-25T10:37:22.974Z
  visibility: public
---

25 Oct, dossiq-to-zero run: the lanes kept re-measuring all boards after every partial refresh while ~150 built fixes were still queued (not on :8080). Ruben: "there is a tendency of you measuring while we still don't have all the fixes, this slows us down and burns unnecessary tokens... get all fixes merged and deployed to origin development and 8080 and then do a new measurement... a round of fixes, deploy and then re-measure."

**Why:** measuring before the queue lands re-reports flags that queued branches already fix, burns lane tokens, and loads the box so integrators' Playwright runs time out (24t1q: 49 load timeouts).

**How to apply:** run in strict rounds. (1) Lanes build fixes from the last measurement; (2) integrators land EVERY queued line (nc-vue batches + promotions, app batches, OR/other PRs), then one :8080 refresh incl. example-set --refresh; (3) ONE full measurement of all boards (one agent or a fixed set), triage; (4) next round. Lanes stop (not idle-measure) while landing runs. Related: [[never-drop-to-zero-agents]] — during landing, keep the integrators and data/review lanes busy, not measurement lanes.

- 2026-11-23 harvest (session e7f5038b, 25 Oct 2026): Ruben added "Can we build the code lanes and get them to 8080 before we measure? so that it's theoretically possible to measure zero" (lanes build every open flag, no measuring, brief DQ-LANE-BUILD-25OCT.md), then "Anyway that we can speed this up". What cut the landing from about 3 hours to 1.5-2:
  - refresh every app except the one still integrating first (REFRESH-4a), so the last step only pulls, builds and reloads that app (about 20 minutes);
  - build the next app batch on top of the previous one in a second clone, run both checks in parallel and merge only the stacked PR; for nc-vue, open the next batch on top of the queued one and cancel the superseded PR's CI so one Playwright run lands both;
  - build :8080 against the nc-vue integration-branch commit as soon as its 14 local gates pass, without waiting for GitHub Playwright and npm (trade-off: :8080 briefly runs code GitHub's Playwright has not passed);
  - cap jest workers (4) and keep few heavy runs during landing; parallel full checks at load 47 timed out tests that pass alone.
