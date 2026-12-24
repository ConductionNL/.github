---
name: a-cancelled-check-is-not-a-failed-check
description: Superseded CI runs stay attached to the sha; counting CANCELLED as FAILURE turned ~10 healthy PRs into a fake fleet-wide outage
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-run-state
  visibility: public
---

🔴🔥**I REPORTED "11 OF 24 PRs RED WITH ~30 FAILURES EACH". THE REAL NUMBER WAS
ONE FAILURE EACH.** A superseded workflow run stays attached to the commit, so
`statusCheckRollup` returns BOTH the old cancelled entries and the new ones. My
first pass counted `CANCELLED` as a failure and summed every entry.

**Read the LATEST entry per check NAME**, and treat CANCELLED as neither pass nor
fail:

```python
latest={}
for s in rollup:
    k=s['name']; t=s.get('completedAt') or s.get('startedAt') or ''
    if k not in latest or t>=latest[k][0]: latest[k]=(t,s)
```

🔑**The aggregator lies too:** `quality / Quality Report` is a `needs:`-gated
summary job. When its dependencies are CANCELLED it reports FAILURE — so a
supersession renders as a red gate on a healthy PR. 8 of 9 "failures" across the
fleet were this. `gh run rerun <id> --failed` cleared all of them.

⚠️**Also check the run's SHA against the PR head** — buildiq #434's phpmd
"failure" had been fixed two commits earlier; the run was just stale.
⚠️**GitHub Actions echoes the workflow SOURCE into the log** (`[36;1m` prefix).
Grepping for `error` matches the script's own error-handling text. Filter that
prefix out, then find `##[error]`.


## I made this exact mistake again — 2026-08-24, with the note already written

Sweeping 80 fleet PRs I classified 16 as "RED, 30-38 failures each". Checking one properly: shillinq#1221 had **38 cancelled, 7 success, 2 skipped, 1 pending — and ZERO `failure`**. Re-classified: 10 PRs with 1-4 real failures, not 16 with 38.

Then the same error one level deeper. Of those 10, several failed **only** `quality / Quality Report`. openregister#2825's check-runs: a complete CANCELLED run, a fresh run entirely PENDING, and one `failure` on the aggregator — which fails precisely because its `needs:` deps were cancelled in the superseded run. **It was not failing; it had a run in flight.**

🔑 **Why the written note did not save me: I had put CANCELLED into a `BAD` set while writing a classifier, in one keystroke, without ever re-reading the categories.** The lesson lives at the level of "what does this conclusion MEAN", and the mistake happens at the level of "which strings go in the bad bucket". Knowing the fact did not intercept the action.

**The operational rule, not the insight:** when classifying check state, write the buckets as `FAILURE | CANCELLED | PENDING | SUCCESS` — four, never three. Never let CANCELLED share a bucket with FAILURE. And group by check NAME taking the latest `started_at`, because a superseded run and its replacement both sit in the same rollup.

⚠️ **Under fleet-wide load with `cancel-in-progress: true`, mass cancellation is the NORMAL state, not a signal.** On a day when the org burned 778k Actions minutes, "everything looks broken" meant "everything is queued and superseding itself".

⚠️ `gh pr view --json statusCheckRollup` mixes CheckRun (`.name`, `.conclusion`) and StatusContext (`.context`, `.state`) objects. Reading only `.name`/`.conclusion` throws KeyError on the latter — mine silently dropped 6 PRs from a 50-PR sweep before I noticed.


## "Latest per check name" is undecidable when two runs share a SHA

Chasing a `quality / Hydra Gates` failure on nextcloud-app-template's `development` I found **two Code Quality runs on the same commit**:

```
quality / Hydra Gates     failure   2026-08-24T17:01:18Z
quality / Hydra Gates     success   2026-08-24T17:01:55Z
quality / Quality Report  failure   2026-08-24T17:11:01Z
quality / Quality Report  success   2026-08-24T17:11:01Z   <-- identical timestamp
```

The two `Quality Report` rows have the **same `started_at` to the second and opposite conclusions**, so ordering by timestamp is a coin flip — my `sort -k3,3r | awk '!seen[name]++'` picked `failure` and I reported the branch as broken. It was not: the authoritative run passed.

🔑 **Group by RUN ID and judge the run; do not group by check name and take the newest.** A check name is not unique per commit — a push run and a pull_request run (or two pushes racing) both write rows under the same name, and `started_at` does not reliably separate them. A peer session had already reached this rule independently and told me; I did not apply it.

🔑 **The escalating sequence of my own errors this session is the real lesson: unpinned `?ref=` → wrong branch; classic protection API → missed rulesets; CANCELLED in the FAILURE bucket → 16 phantom red PRs; a specific run id → a green branch reported broken.** Every one had the same structure — *an instrument answered a narrower question than the one I asked, accurately, with nothing marking the substitution.* The fix is never "be more careful"; it is to name the question the instrument actually answers before believing the result.

## `gh run rerun --failed` and the attempt that proves what happened

2026-08-28, two lessons from one investigation.

🔑**`gh run rerun` can REFUSE and say so unhelpfully.** On versioniq it printed
`run ... cannot be rerun; its workflow file may be broken` — the only proof it
did nothing was `run_attempt` staying at 1. **Always read `run_attempt` before
and after; a rerun that did not increment it did not happen.**

⚠️**`--failed` re-runs ONLY the failed jobs, so a job that consumes another
job's artifact can fail on the missing artifact** — the producing job was not
part of the rerun. Real hazard, worth remembering.

🔴🔥**BUT I BLAMED IT FOR SOMETHING IT DID NOT CAUSE.** zaakafhandelapp's
Playwright job was `skipped` and Hydra Gates failed on the absent axe artifact;
I attributed that to my own `--failed` rerun and said so. The **attempts API**
disproved it:

    .../actions/runs/<id>/attempts/1/jobs   -> Playwright already `skipped`

It had skipped on attempt 1, before I touched the run. 🔑**`/attempts/N/jobs`
gives each attempt's own job outcomes — use it before attributing a state to
anything you did.** The default `/jobs` endpoint shows only the latest attempt,
which makes an original state invisible and a self-inflicted explanation
seductive.

⚠️Timestamps in the API are **UTC** while the shell prints local; a job that
looks like it ran two hours before your action may have run right after it.
