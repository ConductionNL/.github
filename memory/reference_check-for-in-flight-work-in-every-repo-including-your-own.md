---
name: check-for-in-flight-work-in-every-repo-including-your-own
description: "Parallel sessions work the same fleet. I checked for in-flight work in the repos I thought were 'theirs' and skipped the check on the repo I thought was 'mine' — and duplicated a fix that had already merged, then closed my own PR."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-21T10:50:08.716Z
  hub: hub_git-safety
  visibility: public
---

**Several Claude sessions run against this fleet at once**, all committing as
`rubenvdlinde`. A branch or PR you did not open is not evidence that a human
did it — it is probably another session.

**MEASURED 2026-08-21.** Before fixing gate-69 findings I checked shillinq and
scholiq for in-flight work, found `fix/order-detail-page-type` and PR #541, and
correctly stood off both. Then I fixed a flaky decidesk e2e spec **without
running the same check**, because I had worked decidesk all night and thought
of it as mine. #821 had already landed the identical fix ~20 minutes earlier. I
closed my own #822 as a duplicate.

🔑 **Run the check in EVERY repo, especially the one you feel ownership over.**
The feeling of ownership is exactly what suppresses the check.

    gh pr list --repo ConductionNL/<app> --state all --limit 20 \
      --json number,state,headRefName,updatedAt,title
    gh api "repos/ConductionNL/<app>/branches?per_page=100" \
      --jq '[.[]|select(.name|test("<keyword>";"i"))|.name]'

⚠️ **`--state open` is not enough.** #821 was already **MERGED** when I started;
only `--state all`, or a `git log` on the file, would have shown it. Check the
FILE's recent history, not just open PRs:

    git log --oneline -3 origin/development -- <path/to/file>

🔑 **When you do collide, compare the two fixes on merit and keep the better
one.** #821 used `test.slow()` (triples the *configured* budget); mine
hardcoded `test.setTimeout(60_000)`. Theirs survives a retune of the project
cap; mine would silently drift. Closing mine was the right outcome, not a loss.

⚠️ **Also true of the reverse:** two open PRs on the same defect
(shillinq #1063 and #1065, both on `BudgetScenarioController::promote`) mean a
session is ITERATING, not stalled. Do not "help" by merging their red PR or by
opening a third.

Related: [[shared-checkout-branch-switched-under-me]] (the same collision at
working-tree level), [[parallel-agent-worktrees]].
