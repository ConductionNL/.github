---
name: closing-and-reopening-a-pr-can-wedge-its-pull-request-events
description: "One branch stopped receiving pull_request workflow dispatch entirely — push workflows kept firing, so the PR showed 5 green checks where siblings ran 43. A fresh PR did NOT fix it."
metadata:
  node_type: memory
  type: reference
  originSessionId: c87985f6-fc3c-4c6e-a61f-2104225cda68
  modified: 2026-08-31T08:50:22.212Z
  hub: hub_ci-run-state
  visibility: public
---

🔴🔥 **A BRANCH CAN STOP RECEIVING `pull_request` DISPATCH WHILE PUSH WORKFLOWS KEEP FIRING.** The PR then shows *green ticks* — just far fewer of them. `gh pr checks` says "5 pass", nothing pending, which reads as ready to merge.

Measured 2026-08-31 on pipelinq, branch `feat/lead-request-client-contact`. `Code Quality`, `l10n` and `Documentation` (all `pull_request: [opened, reopened, synchronize]`) fired **once**, for the first commit, and never again across four subsequent pushes. `Merge Hygiene` (push-triggered) fired on every one.

✅ **IT CLEARED ON ITS OWN.** After a merge commit was pushed to the branch, `pull_request` dispatch resumed and the PR collected its full 33-check set. So it is TRANSIENT, not a permanent property of the branch — wait and keep pushing rather than recreating anything.

⚠️ **CAUSE UNKNOWN — do not repeat my two wrong guesses:**
1. *"The close/reopen wedged it."* I closed and reopened the PR to re-trigger CI; it did not help. But the dispatch had **already** stopped before that, so the reopen was not the cause.
2. *"Open a fresh PR from the same branch."* I did (#1612 → #1617). The new PR **also** collected only 5 checks, and so did a THIRD PR on a branch descended from it. Recreating the PR is NOT the recovery.

A sibling PR on a different branch (#1615) collected 49 checks normally at the same moment, so this was not an org-wide Actions stall.

🔑 **The tell is the CHECK COUNT against a sibling PR, never the pass/fail ratio.**

```bash
for p in 1612 1615 1609; do echo "$p: $(gh pr checks $p --repo O/R | wc -l)"; done
# 1612: 5   ← wedged        1615: 35        1609: 50
```

Confirm with the triggering event, which shows the gap directly (include cancelled runs — use the API, `gh run list` hides some):

```bash
gh api "repos/O/R/actions/runs?branch=<branch>&per_page=15" \
  --jq '.workflow_runs[] | "\(.head_sha[0:8]) \(.event) \(.status)/\(.conclusion) \(.name)"'
```

**What does work:** `workflow_dispatch` for workflows that declare it —
`gh workflow run code-quality.yml --repo O/R --ref <branch>`. `l10n` declared none, so it could not be rescued that way; its verdict had to come from running the check locally (`npm run test:l10n`).

Same family as [[zero-pending-is-not-a-complete-check-set]]: require the count STABLE **and comparable to siblings** before believing a green.
