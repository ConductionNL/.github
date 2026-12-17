---
name: gate-acceptance-matrix-aborts-unrelated-fixtures-under-load
description: "The hydra-gates acceptance matrix exits 1 on a busy machine because random unrelated fixtures abort before their summary; rerun the named fixture alone before blaming the gate change"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-measurement-errors
  harvested_from: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

On 1 Dec 2026 about 13 agents built gates in ConductionNL/.github at once on one machine (load 50 to 60). The full `test_gate_acceptance_matrix.sh` (about 9 minutes when quiet) exited 1 for most of them, with 1 to 4 failures in fixtures their diff did not touch, different ones each run: `app-chrome/clean`, `seed-required-slugs`, `composer-cooldown-config`, `locale-duplication` and others. Each "aborted before the summary" during the parallel prefetch and reached its expected verdict when run alone. A failure in a coverage row can be a knock-on of the aborted fixture. `test_gate_crashed_checker_is_not_a_finding.sh` hit a 900 s timeout the same way.

**How to apply:**
- Your own bundle passing on both arms is the part that judges your gate.
- Rerun each other failed fixture alone. If it reaches its summary, record it in the PR as a load abort with the fixture name; if it fails alone, it is real.
- Do not run the full matrix from several agents at once on one machine. Nobody checked whether quiet `main` ever shows the same aborts.

Related: [[gate-23-audit-trail-check-fails-at-random-under-pipefail]], [[a-gate-that-emits-nothing-is-not-a-gate]]
