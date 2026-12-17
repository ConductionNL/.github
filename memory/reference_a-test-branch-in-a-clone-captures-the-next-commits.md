---
name: a-test-branch-in-a-clone-captures-the-next-commits
description: "After `git switch -c test/...` in a working clone, later fixes land on the test branch, and CI runs dispatched on the real branch keep testing old code"
metadata:
  node_type: memory
  type: reference
  hub: hub_gates-measurement-errors
  originSessionId: 345c9e75-08c3-4dde-9352-2228e55f7e22
  modified: 2026-12-04T01:19:06.697Z
  visibility: public
---

4 Dec 2026, ministry movie (workspace-demo): I made `test/ministry-scanner` in ~/wd-ministry to try a snapshot fix in a parallel CI run. Three later fixes (pins, a selector fix, the new-Nota step) were committed there, while I kept dispatching the Image workflow on `feat/ministry-movie`. Two runs failed on a bug I had already fixed, and I read their failures as the fix not working.

**How to apply:** make a test branch in a separate clone or worktree, never in the clone you keep working in; or `git switch` back right after pushing it. Before each commit + dispatch, check `git branch --show-current` and compare the run's `headSha` with the commit you meant to test (`gh run view <id> --json headSha`).

Related: [[demo-movie-pipeline]] [[two-agents-in-one-checkout-corrupt-each-others-runs]]
