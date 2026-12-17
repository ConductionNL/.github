---
name: a-check-run-can-be-in-progress-and-already-concluded
description: "Reading PR check state has four distinct traps — a stale duplicate per name, status contradicting conclusion, gh pr view burning the GraphQL budget, and a rerun that silently does not happen"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1dc07e4d-ce7a-43ea-9609-e468fcb93429
  modified: 2026-08-28T05:29:26.604Z
  hub: hub_ci-run-state
  visibility: public
---

Four separate ways the GitHub checks API told me a PR was still running when it
was not, all hit in one session (2026-08-27) while merging 26 PRs.

## 1. TWO ENTRIES PER CHECK NAME — the stale one can be the QUEUED one

A PR carries a check-run per *run*, so the same name appears twice when a
`push` run and a `pull_request` run both attach. On filinq#839:

```
quality / Quality Report   QUEUED     started 16:59   (a push run, starved, never began)
quality / Quality Report   COMPLETED  started 17:19   SUCCESS
```

Counting "any entry not completed" made a settled PR look like work in flight,
and my merge loop sat on **six ready PRs for eleven minutes**. 🔑 **Group by
name, sort by `started_at`, take the last.**

## 2. `status: in_progress` WITH `conclusion: success`

Not a transient — .github#598 held it for **2.7 hours** against a job whose
`timeout-minutes` is 5, while its parent run said `completed/success`.

🔑 A check is settled if `status == completed` **OR** `conclusion` is non-empty.
Keying on `status` alone stalls forever on a finished check.

## 3. `gh pr view --json` IS GRAPHQL, AND THE BUDGET IS SEPARATE

`gh pr view --json` / `gh pr checks` use GraphQL (5,000/hr); `gh api` uses REST
(its own 5,000/hr). Polling 23 PRs per minute exhausted GraphQL in about an
hour, and then:

- a watcher reported **all 23 PRs "clean"**, including two I knew were red;
- the next sweep returned **blank state for PRs already merged**.

Both were failed calls rendering as verdicts. `gh api rate_limit --jq
.resources` shows the two pools separately, and the *error message*, not the
`remaining` figure, is what tells you GraphQL is spent.

🔑 For polling, use REST: `repos/{o}/{r}/pulls/{n}` for state and
`repos/{o}/{r}/commits/{sha}/check-runs?per_page=100` for checks. Same data, a
budget nothing else is spending.

## 4. `gh run rerun` CAN REFUSE AND STILL LOOK LIKE IT WORKED

`gh run rerun <id> --failed` printed *"cannot be rerun; its workflow file may be
broken"*, and a status poll immediately after showed the run `queued` — so I
recorded the job as re-running. It was not: `run_attempt` stayed **1**, and I
went on to describe a single failure as "failed twice", which is the difference
between a flake and a defect.

🔑 `run_attempt` is the only proof a rerun happened. To actually retrigger,
`gh pr update-branch` makes a new head commit and a genuinely new run — and on
an integration-branch PR it also picks up whatever landed meanwhile.

Related: [[a-cancelled-check-is-not-a-failed-check]] ·
[[gh-pr-checks-says-settled-before-a-workflow-registers]] ·
[[would-the-instrument-say-the-same-thing-if-it-were-broken]]

## 5. A PENDING CHECK'S `conclusion` IS THE EMPTY STRING, NOT `null`

Measured 2026-08-30. Waiting on nine PRs with:

```bash
gh pr view "$n" --repo "$s" --json statusCheckRollup \
  --jq '[.statusCheckRollup[]|select(.conclusion==null)]|length'
```

The loop reported **0 pending on its first round** and exited immediately —
while `gh pr view` in the very next command showed 107 checks still running.
`statusCheckRollup` emits a queued check as:

```json
{"name":"quality / Quality Report","status":"QUEUED","conclusion":""}
```

`"" == null` is false in jq, so the filter matched nothing and the wait was a
no-op. The failure mode is the dangerous direction: an instrument that says
*settled* when nothing has run yet, which is the same shape as
[[gh-pr-checks-says-settled-before-a-workflow-registers]].

**Filter on `status`, which is always populated:**

```bash
--jq '[.statusCheckRollup[]|select(.status!="COMPLETED")]|length'
```

Corollary: when that corrected count then sits at *exactly* the same number for
several rounds, it is not slowness — check `gh run list --status queued`. In
this case 166 runs were queued against 5 in progress, the 60-concurrent-job
ceiling in [[fleet-ci-queue-saturation-2026-08-27]], self-inflicted by
pushing ten branches at ~40 checks each.
