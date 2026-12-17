---
name: any-row-at-the-current-head-marks-a-fleet-pr-verified
description: "The fleet verify lanes skip a PR whenever queue/fleet-verdicts.tsv has ANY row at its current head, whatever the verdict; a re-verify request must be keyed on the OLD head"
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

The verify lanes (`~/sig-lanes/vm1/fv.py`, `vm2-bin/cands.sh`) build their "done" set from `(app, pr, headsha)` of every row in `queue/fleet-verdicts.tsv` on the `sig-pipeline/state` branch of openregister, ignoring column 4 (the verdict). So a row at a PR's current head, even one saying "please re-verify", makes the verifiers skip that PR forever.

**How to apply:** after fixing a CONFLICT/RED/BLOCK PR and pushing a new head, leave the new head without a row. To leave a trace, append a row keyed on the OLD head with verdict `REVERIFY` and the new head in the reason (done this way by the FLEETFIX lane, 2026-11-12).

Related: [[a-symlinked-vendor-autoloads-the-other-clones-lib]]
