---
name: hydra-diff-check-needs-dotgithub-clone-beside-it
description: "hydra's diff-check runs the gates from the ConductionNL/.github hydra-gates package and expects a clone at hydra/../.github; without it the gates step crashes or checks nothing and the diff check looks green"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-workflow-wiring
  visibility: public
---

Found on 2026-11-12 by lane cgc3 on keepiq. `hydra/scripts/diff-check.sh` delegates the hydra gates to the package in ConductionNL/.github (`hydra-gates/`), which it looks for next to the hydra checkout (`hydra/../.github`). When that clone is missing, the gates step crashes or runs nothing, and the rest of the diff check still reports green. On a loaded box the next pitfall is the default 300 s `--gates-timeout`.

**How to apply:** before trusting a diff check, make sure `../.github` exists beside hydra and pass a larger `--gates-timeout` under load. Then read the gates step's own output, not just the final verdict.

Related: [[the-merge-gate-had-four-permissive-defects]] [[dead-gates]]
