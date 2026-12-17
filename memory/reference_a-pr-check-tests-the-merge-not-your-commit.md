---
name: a-pr-check-tests-the-merge-not-your-commit
description: A pull_request CI check that fails while the same sha passes locally is testing your branch MERGED INTO the base, so the defect is often in the base, not your commit.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

`check:schema-l10n` failed on decidiq PR #1163 while the identical sha passed
locally, and passed again on a pristine `git archive` of that sha. Both readings
were correct: a `pull_request` run checks out a MERGE of head and base.

The base had moved. #1161 had merged minutes earlier with 7 uncovered schema
strings, taking `development` to 1619 against a baseline of 1612. `development`
was red on its own, verified by extracting `origin/development` alone and running
the check there.

🔑 **The tell is a COUNT that differs, not a pass/fail that differs.** CI said
2040 schema strings, local said 2033. A different input size means a different
tree, which means look at the base before looking at your diff.

🔑 **Diagnose with `git archive <ref> | tar -x -C $(mktemp -d)` plus a copied
`node_modules`.** It answers "does this ref pass on its own" without touching the
shared checkout, and it distinguishes base debt from branch debt in one command.

Fix the base debt in your branch when it blocks you: the next branch cut from
that base hits the same wall. Say in the commit that it is not your defect.

Related: [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]],
[[read-the-exit-code-not-the-summary-line]].
