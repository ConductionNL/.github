---
name: making-a-hydra-gate-advisory-must-update-the-package-invariants-allowlist
description: "The ConductionNL/.github 'Package invariants' test holds a list of gates allowed to be advisory-only, so switching a gate to warning without adding it to that list reds every .github PR."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-workflow-wiring
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

29 Oct 2026: .github #873 (one contract file) was blocked by "Package invariants", which also failed on .github main. Ruben's commit e6ec56b (via .github #871) shipped gate 122 as a warning on purpose, but did not add gate 122 to the test's list of advisory gates. Every .github PR then failed that check, which in turn held up openregister PRs waiting on a .github fix.
The one-line allowlist fix was #874; another session landed the same fix as #879, so #874 was closed as superseded.
- The list is `_ADVISORY_ALLOWED_GATES` (7 19 46 112 113 114 115 116 122 after #874), each with a reason comment. The Hydra Gates job loads its gates from `.github@main`, so land the .github fix first, then re-merge main into the app PR.
**How to apply:** when making a gate advisory, update the Package invariants advisory list in the same PR. When Package invariants is red on main too, check that list first before diagnosing the PR. Before merging a .github fix, check whether a parallel session already merged one.

Related: [[hub_gates-workflow-wiring]] [[a-gate-that-emits-nothing-is-not-a-gate]]
