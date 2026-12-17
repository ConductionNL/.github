---
name: pipestatus-after-command-substitution-is-lost
description: "`x=$(git merge-tree ... | head -1); ${PIPESTATUS[0]}` does not give merge-tree's exit code, so a conflict scan reads every branch as clean"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

On 15 Nov 2026, PRCULL's first scan for conflicting PRs ran `out=$(git merge-tree --write-tree base head | head -1)` and then read `${PIPESTATUS[0]}`. The pipeline runs inside a subshell, so `PIPESTATUS` in the parent describes the assignment, not merge-tree. Every conflict was missed. A fixed script found 322 conflicting branches.

**How to apply:** capture the exit code inside the substitution (`out=$(git merge-tree ...; echo "rc=$?")`), or run merge-tree without a pipe and take `$?` directly. Test the scan against one branch that is known to conflict before trusting a "0 conflicts" result.

A related PRCULL trap: a PR whose commit titles all appear on the base is usually not dead. Continuation builds reuse titles like "feat(x): build y", so compare diffs, not titles.

Related: [[the-instrument-answers-about-something-adjacent]]
