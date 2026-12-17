---
name: a-queued-check-is-absent-from-the-pr-rollup
description: "A QUEUED job's check run is not published to a PR's statusCheckRollup until it starts, so `gh pr checks` shows no row and a job that has not begun looks exactly like one that will never run."
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-run-state
  visibility: public
---

🔴 **`gh pr checks <n>` LISTS NO ROW FOR A JOB THAT IS STILL QUEUED.** The check
run is not published to the pull request's `statusCheckRollup` until the job
starts. So a peer session read "no E2E row on #2009" as "E2E does not run on a
pull request in this repo" and was about to merge without a verdict, on a job
that was sitting in the queue.

🔑 **ASK THE RUN, NOT THE PULL REQUEST**, when a row you expect is missing:

    gh api "repos/<owner>/<repo>/actions/runs/<id>/jobs?per_page=100" \
      --jq '.jobs[] | .name + ": " + .status'

which shows `quality / E2E Tests (Playwright): queued` where the rollup showed
nothing at all.

⚠️ **Same shape as every other instrument that lies**: an absent row and a row
that will never appear are indistinguishable, exactly like a skipped check and
a passed one. Counting rows does not help here — the count is simply lower.

Context, 2026-09-08: `.github` #717 made E2E run on a `pull_request` into
`development`; only `release/` and `sync/` head branches stay deferred. If a row
is missing on any other branch, it is queued, not exempt.

Related: [[a-pr-check-can-be-skipping-so-the-pr-cannot-prove-the-fix]],
[[reading-the-newest-run-compares-different-runs-between-polls]].

## ⚠️ REFINEMENT 2026-09-09: ASKING THE RUN'S JOBS IS NOT A REMEDY EITHER

The rule above says the fix is to ask the RUN's jobs instead of the rollup. **A
job that has not STARTED is missing from the jobs list too**, so both sources are
equally blind to it.

Two agents independently concluded `quality / Quality Report` did not exist,
across five runs and three repos, using `jobs?per_page=100`. It exists. It is the
final **aggregating** job and does not start until the jobs it summarises finish,
and every run they queried was still `in_progress`.

🔑 **The test that separates "absent" from "not yet": does the job appear on a
COMPLETED run of the same workflow?** Nothing short of that distinguishes them.

🔑 What caught it was a contradiction in one agent's own notes: it had earlier
read that job out of a rollup **with a job id**, and fetching that id returned
`conclusion=failure`. A job cannot be both absent and previously failing, so one
of the two readings had to be wrong.

⚠️ Related, same day: **a report-only gate can print a bare `FAIL` line into the
RESULT block.** `[gate-112] newman-reach: FAIL — 17 finding(s).` sits 45 lines
above its actual `WARNING — … Report-only` verdict, while gates 19 and 96 carry
"advisory, non-blocking" on the line itself. So "count the named FAIL lines" is
UNSAFE as stated. **Read the exit code first, which carries the blocking failure
count, then read the FAIL lines against it; where they disagree the exit code
wins.**

## 🔑 TWO RULES OUT OF THAT PAIR, OPPOSITE IN SHAPE

1. **Absence is only evidence once the run is COMPLETE.**
2. **A red aggregate is evidence of nothing beyond its upstreams.** Check the
   STEP LIST before counting it.

`quality / Quality Report` on three PRs: **15 steps, exactly 1 failed** — "Gate,
fail when any upstream job failed" — with all fourteen reporting steps green. So
three open PRs had **three** distinct failures, not the six their rollups showed.
Half the list was one failure counted twice per PR, and a number like that gets
acted on.

🔑 One API call settles it: `gh api repos/<o>/<r>/actions/jobs/<id> --jq
'.steps[]|select(.conclusion!="success")'`.

🔑 The best statement of the underlying error, from the agent that made it:
**a remedy that shares the failure mode of the thing it corrects is not a
remedy, and I reached for it because it had worked before.** Silence from two
sources with a COMMON CAUSE is one observation, not two corroborating ones.

⚠️ **The step list is necessary; the failing step's NAME is what makes it
conclusive.** *"Gate, fail when any upstream job failed"* says in words that it
decided nothing of its own. **A roll-up whose single failure were a reporting
step, a PDF render or a comment post would be a REAL finding wearing the same
shape.** Do not learn "a red Quality Report is always noise".

🔑 And carry the provenance, not an assurance of it: quote job id + head sha, so
a reader can re-pull. A job id from an OLD head resolves for whoever holds the id
and is unfindable to anyone searching the current head, which reads as a
fabrication when it is merely undated.

## ✅ AND THE ROLL-UP ALREADY CHECKS FOR THIS, BY NAME

Fetching the Gate steps on three jobs, identical everywhere:

```
12. Gate — fail when any upstream job failed                        -> failure
13. Gate — a test job that was ENABLED but never ran has no verdict -> success
14. Gate — fail when an upstream job was cancelled mid-run          -> skipped
```

🔑 **Step 13 is the queued-job-has-no-row shape, checked by name, and it PASSED.**
Three named gates cover three different ways a red aggregate could mean
something on its own: an upstream genuinely failed, an upstream was cancelled, an
enabled job never ran. The roll-up we were discounting as noise carries the exact
distinctions two agents spent four exchanges rediscovering by hand.

⚠️ **Corrected rule: a red aggregate is evidence of nothing beyond its upstreams
ONLY WHEN THE FAILING STEP IS THE ONE THAT SAYS SO.** Position in the list is not
the tell. A 14-success-1-failure shape whose failure was the PDF render or the
comment post is a genuine finding about the reporting itself.

🔑 **Provenance separated from its claim by one message is already too far**: two
agents each gave the job id / the method one message AFTER the count it
justified, and neither reader had both in front of them.

## 2026-09-10: it also breaks the standard WAIT LOOP, silently

The obvious way to wait for a PR is:

    until ! gh pr checks <n> | grep -qi pending; do sleep 60; done

**That loop exits immediately while the workflow is queued.** A queued run
publishes no rows at all, so there is nothing `pending` to match, and the loop
reports "settled". On openregister#3564 it returned:

    9 pass, 2 skipping, rows: 11     # the PR normally has 45
    --- failures:                     (none)
    --- gates/e2e:                    (none)

Zero failures, no gate row, no e2e row — which reads exactly like a green PR
and would have been merged with **no verdict from the two checks that matter
most**. The `Code Quality` workflow was `queued` the whole time.

🔑 **Wait on the RUN's status, never on the absence of pending rows** — but the
obvious fix has THE SAME HOLE, and I walked straight into it thirty seconds
later:

    # STILL WRONG: "no incomplete Code Quality run" is satisfied by the run
    # NOT EXISTING YET, which is exactly the state right after a push.
    select(.name=="Code Quality" and .status!="completed") | length == 0

On dossiq#2322 that returned "completed" while the run list held only
`PR #2322 in_progress` and `Merge Hygiene` — no Code Quality run at all yet.
**Absence satisfies a negative predicate just as well as success does**, which
is this whole file's lesson applied one level up.

Require PRESENCE and completion:

    runs = [r for r in workflow_runs if r['name'] == 'Code Quality']
    if not runs:                                    -> keep waiting (absent)
    elif any(r.status != 'completed' for r in runs) -> keep waiting (running)
    else                                            -> done

A working waiter lives at `~/memcap-work/wait-ci.sh` (repo, sha, pr, min-rows).

🔑 **And keep the row COUNT as the tripwire.** 11 rows where the PR normally has
45 is the tell, and it is the same tell as a CONFLICTING PR showing 4 of 46
→ [[check-for-a-parallel-fix-before-building-one]]. Both times the
rollup was green and both times it was green because almost nothing had run.

## And the THIRD shape: a watcher that falls back into history

Having been burned twice, I wrote a watcher that follows the treadmill —
"skip `cancelled` and `skipped` runs, take the newest real one". On dossiq it
reported:

```
run 33901077345 completed: failure
e2e job: quality / E2E Tests (Playwright) | failure
```

**That run was from 2026-09-04, six days earlier, on a different sha.** Every
run from that day had been cancelled, so "newest non-cancelled" walked straight
past them into HISTORY and returned a verdict about somebody else's commit. It
would have read as "my e2e failed".

🔑 **Pin the watcher to the SHA you care about**, never to "newest good run on
the branch":

    gh api "repos/O/R/actions/runs?head_sha=$SHA"

and treat an empty list as *keep waiting*, not as an answer. Filtering by
status without also filtering by sha is how a stale success or failure gets
attributed to your change.

⚠️ On a repo merging every few minutes (dossiq: five merges in the hour, 23
runs queued) the branch run may NEVER survive to completion — each push cancels
the pending one. There is no verdict to wait for; say so rather than waiting.
→ [[a-concurrency-queue-holds-one-pending-run-so-pushes-still-cancel]]
