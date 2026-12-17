---
name: cancelled-is-not-failed-and-red-bases
description: "CANCELLED check-runs are not failures and not passes — counting them as red inflated a backlog 5x; and when every base is red, PR-vs-base is the only sound test"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-22T16:35:05.529Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

Measured 2026-08-15/16 triaging 128 open PRs across the 18-app fleet.

## 🔴🔥🔥🔥 CANCELLED IS NOT FAILED — AND IT IS NOT PASSED EITHER

Classifying PRs with
`select(.conclusion=="FAILURE" or .conclusion=="CANCELLED" or .conclusion=="TIMED_OUT")`
called **38 PRs red**. Of **846** non-success check-runs:

| conclusion | count |
|---|---|
| SUCCESS | 1661 |
| **CANCELLED** | **501** |
| SKIPPED | 318 |
| (empty = still running) | 284 |
| FAILURE | 245 |

🔑 A cancelled run is **no evidence at all** — a concurrency group superseded it.
My own 3-JSON-file PR showed **31 CANCELLED** and I briefly read it as "fails 31
checks", which is impossible for that diff and was the tell. Several PRs in the
backlog carry 30+ cancelled checks and have **never actually been evaluated**;
they need a re-run, not a re-read.

⚠️ `select(.conclusion=="FAILURE")` returning *nothing* while a counter says 31
is the discriminator. Always group by conclusion before believing a count.

### ⚠️ …BUT THAT DISCRIMINATOR IS NOT ENOUGH — A CANCELLED RUN EMITS A REAL `FAILURE`

Measured 2026-08-22 on dossiq#1329. The rollup read **28 CANCELLED + 38 SUCCESS +
8 SKIPPED + 1 FAILURE**. That single `FAILURE` was `quality / Quality Report` —
the **aggregating job** of the cancelled *push* run, which fails (not cancels)
because the jobs it depends on were cancelled. Filtering on `FAILURE` alone still
shows one, so "any FAILURE ⇒ the PR is red" is wrong.

🔑 **Group by RUN ID, not by conclusion.** Conclusion tells you what happened to a
job; only the run id tells you which *question* it was answering.

```
gh api "repos/<o>/<r>/commits/<sha>/check-runs?per_page=100" \
  --jq '.check_runs[] | "\(.conclusion)\t\(.name)\t\(.details_url)"' \
  | sed 's#.*/actions/runs/##; s#/job/.*##'
```
Then judge ONLY the `pull_request`-event run. On dossiq that run was **32 success
+ 5 skipped, zero failures**, and every red thing on the page — the 28 cancels
*and* the failure — belonged to push run `32583397374`.

Both runs are attached to the same commit, so they render as one undifferentiated
list of ticks and crosses in every UI and in `gh pr checks`.

## 🔴🔥🔥 EVERY BASE WAS RED — SO "IS IT GREEN" IS THE WRONG QUESTION

All **18 of 18** `development` branches fail `Code Quality` (Hydra Gates on
18/18; PHPUnit on 19 matrix cells; E2E on 5). No PR in the fleet can be green,
because its base is not.

🔑 The only sound test is **does this PR add a failure its base does not already
have** — the same shape as the earlier "merged RED, on measurement not on green"
lesson. Practical recipe, used four times tonight:

1. Take the last **COMPLETED** base run (`conclusion=="success" or "failure"`),
   never the latest — the latest is usually still in progress and its empty
   conclusion reads as green.
2. Run the full suite on a **pristine copy of the base** in the *same*
   container at the *same* path, so the environment is held constant.
3. Diff the **SETS of failing test names**, not the counts.

⚠️ Identical counts, different content: openconnector was 75 errors / 2 failures
on BOTH sides, and the set difference was exactly one test moving to passing.

## 🔑 A layer that cannot resolve the class cannot judge the change

procest's suite errored **identically** on both sides standalone
(`UnknownTypeException: ObjectServiceInterface does not exist`), so local runs
could not discriminate at all. Preloading the real interfaces with
`php -d auto_prepend_file=…` (a runtime aid, NOT a code change) reproduced CI's
numbers exactly — 1931 tests, 2 errors, 1 failure — and then showed 0/0.

Same shape in scholiq: standalone resolves `tests/Stubs`, so the CI failure is
**unreproducible locally** and the stub must be fixed in the same commit or the
suite stays green standalone and red in CI.

See [[test-doubles-pinned-to-a-signature-that-moved]] and
[[verify-harness-mixes-branches]].
