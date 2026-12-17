---
name: a-conflicted-pr-gets-no-pull-request-workflow-runs
description: A PR with merge conflicts showed 4 green checks while siblings ran 49 — GitHub dispatches no pull_request workflows when it cannot compute the merge commit
metadata:
  node_type: memory
  type: reference
  originSessionId: 4ea5199f-2308-4c57-9339-7063678b07b7
  modified: 2026-09-02T17:43:05.137Z
  hub: hub_ci-run-state
  visibility: public
---

# A conflicted PR shows green checks and runs almost none of them

**Happened 2026-09-02** on dossiq#1677.

The PR reported **4 checks, all passing**. Sibling PRs on the same repo were
running **49**. I nearly admin-merged on that "green".

## The cause, and it is diagnosable in one command

```
gh pr view <n> --json mergeable,mergeStateStatus
# mergeable=CONFLICTING  mergeState=DIRTY
```

`pull_request` workflows run against the **merge commit** GitHub computes
between head and base. When the PR conflicts, that commit does not exist, so
GitHub dispatches **nothing** for the `pull_request` event. There is no error,
no queued run, no "blocked" badge on the checks list.

The four green checks were real but came from other events entirely: `push` on
the branch (Merge Hygiene) and the `dynamic refs/pull/<n>/head` run. Those do
not need a merge commit, so they run and go green while the entire quality
pipeline — PHPUnit, phpstan, psalm, coverage, the gates — never starts.

## Why the existing "count the checks" rule was not enough

`reference_zero-pending-is-not-a-complete-check-set` says to count STABLE checks
across two polls and treat "far below siblings" as the tell. That fired here —
4 against 49 — but I first misread the cause as the known
`pull_request`-dispatch wedge, which has no fix and would have justified merging
anyway. **The conflict has a fix, and it is the ordinary one.** So when the
count is short, check `mergeable` BEFORE concluding the dispatch is wedged.

## The fix

Merge the base branch in and resolve. The full 49-check set dispatched
immediately afterwards, and it found two real failures the 4 green checks had
said nothing about: a prettier violation and a coverage-ratchet drop.

## Cheap check, worth doing on every PR before trusting green

```
gh pr checks <n> --json name,bucket | jq 'length'      # yours
gh pr checks <recently-merged-PR> --json name,bucket | jq 'length'   # normal
```

Two numbers. If they differ by an order of magnitude, the green is not a pass.
