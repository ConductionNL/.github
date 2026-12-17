---
name: a-free-gate-number-can-be-taken-while-your-branch-is-open
description: "Gate 104 was free when the branch was cut and claimed by another branch before it merged; the renumber must anchor on the gate name, not the number."
metadata:
  node_type: memory
  type: reference
  originSessionId: 72b7dfd3-103d-4c12-a467-30c0343465d0
  modified: 2026-09-01T07:06:26.449Z
  hub: hub_ci-local-verdicts
  visibility: public
---

**Picking the next free gate number when you cut the branch is NOT enough. Another branch can take it while yours is open.**

2026-08-31/09-01. `duplicate-page-refresh` was numbered **104** after reading every `# GATE <n>` and every `_pass/_fail/_skip` call site: 103 was genuinely the highest. While the PR sat in CI, `reports-one-page` merged to `main` on **104**. The merge produced:

```
gate-104 is claimed by: duplicate-page-refresh reports-one-page
```

🔑 **`check_gate_numbers_unique.sh` is the detector, and it only fires after you merge main in.** A branch that never merges main reports a clean number check right up to the moment it lands. Re-read the number off the CALL SITES on **current** `origin/main` immediately before merging, not once at the start:

```bash
git show origin/main:hydra-gates/scripts/run-hydra-gates.sh \
  | grep -oE '_(pass|fail|skip) [0-9]+ "[^"]+"' \
  | sed -E 's/^_(pass|fail|skip) ([0-9]+) "([^"]+)"$/\2 \3/' | sort -n -u
```

🔴 **RENUMBER BY GATE NAME, NEVER BY THE BARE NUMBER.** The runner mentioned `104` **sixteen** times: 6 were `reports-one-page`'s own call sites, 4 were mine, 2 were unrelated (a count of 277 @spec findings "across 104 distinct targets", and a literal list of gate ids `15 22 53 68 104`). A `sed s/104/105/g` would have corrupted the gate that had just landed. Anchor on `104 "duplicate-page-refresh"` and assert the count both before and after.

⚠️ **Two suites must be re-run after a renumber, and they check different things**: `check_gate_numbers_unique.sh` (identity) and `test_gate_acceptance_matrix.sh` (the coverage ratchet). The matrix also catches the OTHER half of this: *"gate-N is DECLARED by the runner but has neither a planted/clean fixture nor a reasoned row in UNCOVERED.md. A gate can be added to the runner and never tested; this is that moment."* A dedicated `scripts/lib/test_check_*.sh` suite does NOT satisfy it: that tests the checker, the bundle drives the whole runner.

Related: [[a-parallel-session-orphaned-my-commit-in-a-shared-checkout]] · [[the-page-actions-menu-always-carries-refresh]] · [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]]
