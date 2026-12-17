---
name: board-to-zero-playbook-lessons-from-dossiq
description: "Lessons from the Oct 2026 dossiq-to-zero run, written into pipelinq's brief at Ruben's request (27 Oct): example data first and tested with the real loader, fix the measuring tool before chasing flags, count by strict verdict, read sizes from board files, one owner per shared component."
metadata:
  type: feedback
  node_type: memory
  hub: hub_agent-orchestration
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Ruben asked (27 Oct 2026): "are there lessons from dossiq (like first get example data in order) that we could use to speed up pipelinq?"
1. **Example data first:** about a third of dossiq's remaining items were data; pipelinq lanes first compared every board with the example data (48 boards redrawn, 43 data gaps) before measuring.
2. **Test data with the real loader:** pipelinq's own data check passed records the loader then refused, and one refusal blocked the whole example set for every app, so dossiq's data did not reach :8080 either. Every data PR now runs the real loader check before hand-back (read-only branch check, never during a refresh or measurement, one at a time).
3. **Fix the measuring tool before lanes chase flags**, and count by the strict verdict from round one.
4. **Read sizes from the board files, never by eye** (a misread 202 vs 254px button cost a round).
5. **One lane owns each shared component.**
6. **Check that boards copying each other still match** (a change on one case board must reach the boards that draw it as a backdrop).
**How to apply:** put these in the brief of every new app's board run (portaliq, learniq).

Related: [[fix-deploy-then-measure-rounds]] [[resolve-every-flag-before-measuring]] [[openregister-example-set-loader]] [[compdiff-measures-board-vs-live-strict-verdict-tolerances-and-freshness]]
