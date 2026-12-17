---
name: screen-review-programme-2026-10
description: "Ruben's screen-by-screen review on identity.conduction.nl/screens (started 2026-10-09 with dossiq/DqDashboard): he reviews, Claude facilitates and realigns board, spec, capability row and code; ledger ~/memcap-work/screen-review/STATE.md"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 996cca68-a7f2-4025-a6d0-7b37ec4d98fc.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

From 2026-10-09 Ruben reviews app screens one by one on identity.conduction.nl/screens/board?id=<app>/<Board> (started with dossiq DqDashboard, DqMijnWerk, DqAanMijToegewezen, DqTeamwachtrij, DqZaak, then pipelinq and opencatalogi boards). His words: "Ik wil zelf reviewen aan de hand van de screens, de rest is aan jou om te faciliteren."

Method per remark: answer from four layers (board, OpenSpec spec, capability row, code), ask his decisions batched via AskUserQuestion, then process in this order: board in design-system (build.py, capabilities.py, components.py), spec or OpenSpec change, manifest and code, capability row. Afterwards check the four layers agree again. The board is the UI norm (his decision 130). He chose not to compare against the live :8080 instance during the review.

Ledger: `~/memcap-work/screen-review/STATE.md` (decisions D1 to D34 and PR state), lane rules in `~/lanes/RULES.md` and `~/lanes/CI-FIX-BRIEF.md`, live findings of the :8098 re-check in `~/review-check/FINDINGS.md`. By 2026-10-11 every remark and both live re-check rounds were merged; nextcloud-vue 2.79.0 released and adopted by dossiq.

Ruben said the per-screen decisions do not need memory notes ("We hoeven niks toe te voegen aan het geheugen hiervoor"); they live in the ledger, the specs and the code.

**Why:** a resumed session needs to know the method and where the ledger is; ~/memcap-work folders can vanish, so check the ledger exists before relying on it.
**How to apply:** for a new review round, read STATE.md first, keep decisions there, and keep the four layers aligned after every change.

Related: [[keep-screens-progress-page-updated]]
