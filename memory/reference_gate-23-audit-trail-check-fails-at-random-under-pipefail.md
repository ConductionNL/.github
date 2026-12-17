---
name: gate-23-audit-trail-check-fails-at-random-under-pipefail
description: "Hydra gate 23's audit-trail check runs _code_lines | grep -q under pipefail, so it fails about one run in four on compliant code (SIGPIPE race, Oct 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Found 4 Oct 2026 by shillinq lane 28 on #1862: the compliant audit-trail listener was flagged in 80 of 300 runs. `grep -q` exits on its first match and closes the pipe; `_code_lines` dies on SIGPIPE and `pipefail` turns that into a failed check. Evidence and the one-line fix: `~/memcap-work/build-all/for-ruben/hydra-gates-gate23-pipefail-race.md` (fix belongs in ConductionNL/.github). Gate 23 became blocking at 2026-10-03 00:00 UTC.

**How to apply:** a gate-23 count that differs between two runs of the same tree is this race, not your diff. Compare the PR's count with development's latest run, and rerun before blaming the code.

Related: [[head-on-a-pipeline-sigpipes-the-command-and-reports-zero]], [[gate-23-exceptions-are-adrs-that-name-their-rules]]
