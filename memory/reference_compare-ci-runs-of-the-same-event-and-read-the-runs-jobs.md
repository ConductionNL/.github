---
name: compare-ci-runs-of-the-same-event-and-read-the-runs-jobs
description: "Before/after CI comparisons lied four ways on 20 Sep 2026 (different trigger events, unexpanded skipped matrix jobs, reduced PR matrices, check-runs vs jobs API); compare same-event runs through /runs/<id>/jobs"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

1. **Different trigger events.** dossiq's parent run was `workflow_dispatch` (runs e2e), the head run a push (does not): 61 checks against 58, so "8 jobs fixed" was really 3.
2. **Skipped matrix jobs** are never expanded, so their name shows the raw `${{ ... }}` template: a skip, not a broken input.
3. **PR runs use reduce-pr-matrix**: one PHPUnit cell ran and five never executed, which read as "6 to 1 fixed".
4. **Check-runs vs jobs**: the commit's check-runs listed 10 failures where the run's jobs API listed 13 for the same run.

**How to apply:** compare push run to push run on the same workflow, read `/runs/<id>/jobs`, and say which source you used.

Related: [[a-cancelled-check-is-not-a-failed-check]]
