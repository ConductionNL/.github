---
name: openregister-has-two-architecture-checks-the-modularity-ratchet-misses-component-edges
description: "openregister's modularity ratchet allows Files -> Core, but ComponentDependencyRulesTest forbids any cross-component edge outside lib/Kernel/Contracts; a merge that runs only the first turns main red"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-scope-and-baselines
  originSessionId: 62e319a7-daf0-4874-a9f5-f2d6ed76fcc0
  modified: 2026-11-23T22:47:45.521Z
  visibility: public
---

openregister has two architecture checks that answer different questions:

- `python3 tools/sig/modularity_check.py --check`: the area order of the functional areas. A reference from a higher area to a lower one is allowed, so Files -> Core passes.
- `tests/Unit/Architecture/ComponentDependencyRulesTest.php` (ADR-013 rule 1): a component reaches another one only through a contract in `lib/Kernel/Contracts`, and the edge baseline must never grow. Here Files -> Core is a violation, and so is a Kernel contract that names a Core class.

On 2026-11-23 my private modularity lander merged #10996 (X13, Files-owned ports). It ran only the merged files' own tests and the ratchet, both green. The PR added 4 Files -> Core edges, which turned main red for about 1.5 hours and made the integrator (apps-extra-19) mark innocent PRs red. Fixed by revert #11024.

**How to apply:**
- Every modularity merge also runs `ComponentDependencyRulesTest` (about 30 s). Never run the whole `tests/Unit/Architecture` suite for this: it took more than 27 minutes.
- Since 2026-11-23, modularity PRs stay open against main and land through the integrator (`sig-pipeline/state`, APPROVE verdicts in `verdicts.txt` from 8 cloud reviewers), not through a private lander. Stacks say "depends on #N" in the PR body.

Related: [[the-instrument-answers-about-something-adjacent]]
