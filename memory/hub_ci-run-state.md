---
name: hub_ci-run-state
description: "How a GitHub Actions run, job, check rollup or API answer misreports the CI verdict: which run you read, what the rollup shows, truncated or stale API pages, required contexts and dispatch lanes"
metadata:
  type: reference
  node_type: hub
  hub: hub_ci-lies
  visibility: public
---

# Reading GitHub check runs and PR rollups

**Belongs here:** memories about reading a CI verdict off GitHub: picking the right run (event, order, cancelled, skipped), PR rollups and check counts, API pages that truncate or go stale, required contexts, rulesets and dispatch lanes.

**Not here:** exit codes and logs of commands run locally → [[hub_ci-local-verdicts]] · measuring a stale branch, checkout or release → [[hub_ci-stale-world]] · gates whose absence looks like success → [[dead-gates]]

## Which run you are reading: events, order, cancelled and skipped runs

- 🔴🔥**A CI RESULT DESCRIBES THE SHA IT ANALYSED, NOT THE TREE**: phpstan named `AskPersonTaskStore.php:167`, the tip no longer had it, and I called a correct diagnosis wrong → [sha-is-a-question](reference_a-ci-result-describes-the-sha-it-analysed-not-the-tree.md). 🔑when the result and the tree disagree, THAT is the finding (it was fixed in between); name the ref behind each fact and `grep -c`, never eyeball. Three shapes in one afternoon: reading code, `head_sha` blame, and a release reported from the wrong run.

- 🔴🔥**A SHA YOUR OWN SWEEP PRODUCED IS NOT EVIDENCE UNTIL IT IS IN `gh run list`**: I called a clean regression FLAKY off a red-green-red table whose green SHA does not exist in that repo's history, and shipped a poll-widening "fix" that changed nothing → [phantom-sha-flap](reference_a-flap-diagnosis-built-on-a-sha-that-was-never-in-the-run-list.md). 🔑red-green-red is a flap ONLY if all three runs exist; two reds with an imagined green between them is a regression. ⚠️`.first()` on a page-wide selector finds the PLATFORM's element (NC header search), not the app's.

- 🔑**A verdict counts only when completed, LATEST run per sha, filtered by event, with a job-count floor — NOT MEASURED ≠ PASSED.** · **read the failed STEP NAME** · **phpcs 4 exit codes are a BITMASK.**

- ⚠️🔥**`gh run list --branch X` AND `gh api .../runs?head_sha=` BOTH RETURN `pull_request` RUNS** — use `--event push` / `&event=push`. PINNING THE SHA IS NOT ENOUGH: one head carries a push run AND a PR run, so taking `[0]` is a coin flip. 2026-08-29: shillinq's push run was SUCCESS while its PR run failed — I called development red for several turns and blamed another session.

- 🔴🔥**CANCELLED ≠ FAILED** → [cancelled-not-failed](reference_a-cancelled-check-is-not-a-failed-check.md) · aggregator over cancelled deps says FAILURE → [release-self-cancel](reference_a-release-pr-cancelled-its-own-release-run.md) · ⚠️`if: failure()` does NOT fire on CANCELLED → [instrument-lies](reference_the-instrument-reported-success-four-times.md).

- 🔴🔥**`run list --status completed` IS NOT TIME-ORDERED**: `[0]` read an older run; **`pending=0` never arrives in a live fleet** → [fleet-verdict](reference_measuring-a-live-fleets-verdict.md). 🔑`sort_by(.createdAt)|reverse`; ⚠️`contents/` with no `?ref=` answers from the DEFAULT branch.

- 🔴🔥**THE SAME SHA RUN TWICE SETTLES FLAKY vs BROKEN** → [same-sha-twice](reference_the-same-sha-run-twice-settles-flaky-versus-broken.md). 🔑ONE SHA CARRIES DISAGREEING CHECK-RUNS (push vs pull_request); enumerate them.

### Code Quality on `development` almost never reaches a verdict (2026-09-08)
Measured on dossiq over 12 runs in one morning: 9 cancelled, 2 failed, 0 succeeded. Every run is a `push` event and every merge supersedes the previous one, so a run only finishes if it happens to sit idle long enough.

This is DELIBERATE, not a misconfiguration. The shared `quality.yml` says so in its own comments: "Superseding a push run with a newer push run is correct and stays exactly [as is]" and "69% of `development` push runs (139 of 200) end cancelled, because merges [outpace runs]. This does NOT reduce push-side cancellation, which is a cadence problem." The app's own `code-quality.yml` already sets `cancel-in-progress: ${{ github.event_name != 'push' }}`; the caller's group is not what kills them.

🔑 Consequences: **E2E runs only on the development push, so on a busy day NOTHING is e2e-verified by CI.** Verify locally against the dev instance per change, and to get one real CI verdict, stop merging and let the queue drain. A green tick on an app PR says nothing about e2e, and a cancelled run is not a verdict.

- 🔴🔥**"THE LATEST RUN" IS A MOVING TARGET**: `runs?per_page=1` polled twice describes DIFFERENT runs; an empty `.conclusion` is not a colour → [moving-run](reference_reading-the-newest-run-compares-different-runs-between-polls.md). 🔑pin the run ID once; prefer the gate ARTIFACT over the job log.

- 🔴🔥**"NO FAILING JOBS" IS TRUE OF A CANCELLED RUN** (2026-09-11): my own monitor filtered `jobs[] | select(.conclusion=="failure")`, got an empty list for a run whose conclusion was `cancelled`, and printed "no failing jobs". True and meaningless: the jobs never ran. 🔑 A completion check must require the RUN's conclusion to be `success`, and list every job whose conclusion is not `success` or `skipped`, so `cancelled` and `timed_out` surface instead of vanishing into an empty failure list. Same class as a check that did not run reading as a pass.

### `conclusion` answers "did this satisfy the gate", NOT "did the command succeed" (2026-09-12)

The general form behind four separate wrong readings in one day. The Actions API's `conclusion` field is a **gate verdict**, and four different things make a failure read as fine:

| what happened | what `conclusion` says |
|---|---|
| run **cancelled** by the concurrency queue | `cancelled`, and it has **no failing jobs** |
| job skipped by a path filter or `if:` | `skipped` |
| step ran, failed, carried `continue-on-error` | **`success`**, while its log ends `exit 1` |
| conditionally-skipped **matrix** job | a single UNEXPANDED context, e.g. `PHPUnit (PHP ${{ matrix.php-version }}, …)` |

🔑 The third is the nastiest: **the step ran, it failed, and the API reports success.** Counting checks by name does not protect against it. dossiq's e2e skip-discipline gate is exactly this, so it complained truthfully and could not redden anything.

🔑 **Ask "did the command succeed", which lives in the log and the exit code, not in `conclusion`.** And when reading a multi-step job, **find the FIRST failing step**: dossiq's e2e looked like a reporter fault, but step 15 `Build additional app frontends` failed on a sibling app's `npm ci`, steps 16-24 were skipped, and the loud annotation described the consequence.

### "Newest conclusive run" is not "newest run" when most are cancelled (2026-09-12)

dossiq `development` had **36 of 48** Code Quality push runs cancelled in one day, because a drain-the-backlog merge rate kept moving the head and `cancel-in-progress` kills the run for the previous commit. Two consequences, and the second is the trap:

1. **There was no successful run for five hours** (last at 10:55). The mainline was continuously merged into and never verified end to end. A Playwright suite cancelled 74% of the time on the mainline is not a red suite, it is **no verdict at all**, which is worse because there is nothing to react to.
2. 🔑 **A query for "the newest run with a conclusion" returns an arbitrarily STALE run**, because every run since is `cancelled`. An agent asking for newest-conclusive was handed a run from hours earlier, with eleven red jobs from before that day's fixes, and would have reported it as the current state. I made the same read myself.

**The fix that works:** put a FLOOR on the run id or timestamp so only a run created after the change you care about can satisfy the query, and read twice requiring agreement (the runs API also intermittently answers a stale page). Never let "conclusive" stand in for "current".

⚠️ **And `cancel-in-progress` on a mainline branch is the wrong trade during a backlog drain.** It optimises for verifying the newest commit cheaply, which is right when merges are occasional and produces nothing at all when they are continuous. The cure is to stop merging long enough for one run to finish; coordinate it with the other sessions, since they are competing for the same capacity.

- 🔴🔥**A `continue-on-error` STEP REPORTS conclusion `success` WHILE ITS LOG ENDS `exit 1`**, and a CANCELLED run has no failing jobs (35 of 47 on dossiq dev, 74%) → [false-success](reference_a-continue-on-error-step-reports-success-while-failing.md). 🔑counting checks by name cannot see either; read WHICH STEP failed first, and read `status` not just `conclusion`.

### A THIRD false-green run state: `conclusion: skipped` (2026-09-20)

Alongside `cancelled`, a whole WORKFLOW RUN can report `conclusion: skipped`. pipelinq
had **two `Code Quality` runs on the same sha**: `35476242492` (the real push run,
`success`, 37 jobs) and `35476244789` (`completed` / **`skipped`**, the one not to read).

A skipped run is `status: completed` with zero failing jobs, exactly like a cancelled
one, so "did any job fail?" answers NO for both.

🔑 The safe selector, which handles all three, is to take the newest run whose
`conclusion` is literally `"success"` or `"failure"` and ignore everything else:

```bash
jq '[.workflow_runs[]|select(.conclusion=="success" or .conclusion=="failure")][0].id'
```

Never `[0].id` on the raw list, and never test `status=="completed"`.

Also confirmed the same day, on the JOB level rather than the run level: a job read as
`conclusion: null` while `status: in_progress`, and a lane reported it as
`completed / success` before it had finished. A null conclusion is NOT a verdict;
re-read rather than believing a report that asserts one.

Belongs with the family: **a check that did not run looks exactly like one that passed.**

- 🔴🔥**A `pull_request` CI RUN IS DEDUPED AGAINST THE PUSH RUN, SO ITS JOB READS `skipped` — AND THAT IS
  NOT THE BASELINE.** `gh run list --limit 1` on `development` handed me the pull_request run, whose single
  `quality` job was `skipped`. I concluded "this repo has no usable CI baseline" and told a lane so. The
  **push** run on the same sha was fully green across 40 jobs including Hydra Gates and all six PHPUnit
  cells. That reversed a conclusion: because `development` IS green, the lane's two gate failures were its
  OWN, not inherited. 🔑 Filter by event: `--json event,conclusion --jq '[.[]|select(.event=="push")]'`.
  Establish inherited-vs-own from the **push** run of the base branch, and name the run id in the PR body.

## The PR rollup and its check count: conflicting, queued, dispatched and foreign checks

- 🔴🔥**A CANCELLED RUN'S NEVER-STARTED JOBS REPORT AS `fail` IN THE PR ROLLUP — openregister#2803 read as 25 failures while the PR run was 32/32 green.** The push-event run was cancelled by concurrency the moment the `pull_request` run started; `gh pr checks` lists BOTH runs' jobs against the same sha and renders the cancelled one's jobs red. 🔑**the tell is a job name with an UNEXPANDED matrix expression** (`PHPUnit (PHP ${{ matrix.php-version }}, …)`) — a row that never expanded never ran. Group by `runId` + `event` and take the `pull_request` run's own conclusion; `gh run view <id> --json conclusion` is the authority, not the rollup.

### A check from ANOTHER pull request appears in this one's rollup

2026-08-30, opencatalogi. The `development → beta` promotion #1227 showed
`branch-protection / check-branch` FAILED, and the log read:

    PR: development → main
    ::error::Pull requests to main must come from 'beta', ...

#1227 targets **beta**, not main. The failure belonged to **#1177**, a
mis-targeted `development → main` PR left open since July. Both share the head
branch `development`, so GitHub attaches one run to both:

    run 33304773473  head_branch=development  prs=[1227, 1177]

🔑 **A rollup is keyed by head SHA, not by pull request.** Any other open PR
with the same head contributes its checks here. An unattended merge guard that
reads `statusCheckRollup` will therefore refuse a perfectly green PR — or, worse
in the other direction, be reassured by a green from a PR with a different base.

Tell them apart by reading the run's own `pull_requests[]` and `base_ref`, not
the check name. The fix here was to close the mis-targeted PR; the general rule
is that a stale PR aimed at a branch it can never merge into is not inert — it
poisons its siblings' status.

- 🔴🔥**A CLOSED PR'S FAILING CHECK STILL REDDENS A LIVE PR** sharing the head branch; `--jq .pull_requests` MISATTRIBUTES it, and `gh run rerun` replays the closed PR's context → [closed-pr-check](reference_a-closed-prs-failing-check-still-reddens-a-live-pr.md). 🔑read the JOB LOG for `PR: X → Y`; when the CLI log is empty use `gh api .../actions/jobs/{id}/logs`.

- 🔴🔥**PR CHECK STATE LIES 4 WAYS** → [check-state-lies](reference_a-check-run-can-be-in-progress-and-already-concluded.md) · "settled" over 6 of ~40 → [settles-early](reference_gh-pr-checks-says-settled-before-a-workflow-registers.md) · merged PR replays its last red run → [merged-early](reference_a-pr-can-merge-while-your-fixes-are-still-on-its-branch.md). 🔑wait on the RUN.

- 🔴🔥**TWO FIX PRs CAN DEADLOCK**: each red on the check the other fixes; a green-waiter waits forever → [pr-deadlock](reference_two-fix-prs-can-deadlock-each-other.md). ⚠️a linter that cannot RUN hides its findings: fixing the config surfaced 44 more.

- 🔴🔥**A CONFLICTING PR RUNS NO CI AT ALL**: the tell is the check COUNT, not the colour → [conflicted-pr-ci](reference_a-conflicted-pr-silently-gets-no-ci.md) · `--branch`/`?head_sha=` also return `pull_request` runs; use `--event push` → [hub_ci-lies.md](hub_ci-lies.md).

- 🔴**A MERGE SWEEP CAN OUTRUN ITS OWN CI** → [sweep-outruns-ci](reference_a-merge-sweep-can-outrun-its-own-ci.md) · a loop that `continue`s on error reports a blackout as unanimous success → [blackout-as-success](reference_a-loop-that-continues-on-error-reports-a-blackout-as-success.md).

- 🔴🔥**ZERO PENDING IS NOT A COMPLETE CHECK SET**: `gh pr checks` lists only REGISTERED checks; merged a stable release on 5 of 36 → [incomplete-checkset](reference_zero-pending-is-not-a-complete-check-set.md). 🔑count STABLE across two polls; far below siblings is the tell.

- 🔴🔥**A CONFLICTED PR RUNS ALMOST NO CHECKS AND SHOWS THEM GREEN**: 4 passing where siblings ran 49 — no `pull_request` workflows dispatch → [conflicted-pr-no-ci](reference_a-conflicted-pr-gets-no-pull-request-workflow-runs.md). 🔑`gh pr view --json mergeable` FIRST.

- 🔴**A PR REBASED MINUTES AGO IS NOT A PR THAT FAILED**: `gh pr checks` still answers PRE-rebase, so my sweep re-rebased 5 PRs on 3 passes and never converged → [rebase-thrash](reference_judging-a-pr-mid-rebase-causes-rebase-thrash.md). 🔑gate on `updatedAt` (<30min = settling); wait long, judge ONCE.
- 🔴**`mergeable` IS `UNKNOWN` ON THE FIRST READ** (GitHub computes it lazily): a one-shot read skipped 76 of 88 PRs; polling merged 53 → [mergeable-lazy](reference_github-computes-mergeability-lazily.md). 🔑a batch conflicts its own siblings; `@dependabot rebase` also clears a red that is just a stale base.
- 🔴🔥**A `CONFLICTING` PR RUNS ZERO WORKFLOWS AND STILL SHOWS 4 GREEN CHECKS** (of 49) → [conflicting-no-ci](reference_a-conflicting-pr-runs-no-workflows-and-still-shows-green-checks.md). 🔑COUNT the checks.

- 🔴🔥**A QUEUED JOB'S CHECK RUN IS NOT IN `statusCheckRollup` YET**: "no E2E row" read as "E2E never runs on a PR here", and I told the user so → [queued-not-published](reference_a-queued-jobs-check-run-is-not-published-yet.md). 🔑ask the RUN for `/jobs`, not the PR for its rollup.

🔴🔥**A `pull_request` CODE-SCANNING CHECK REPORTS ALERTS PRESENT IN THE MERGE
COMMIT, NOT ALERTS THE PR INTRODUCED.** So an INHERITED alert surfaces as
*"1 new alert including 1 high severity security vulnerability"* on a branch that
did not touch the file.

2026-09-09, `.github#728`: CodeQL red on a branch whose fifteen files are all
under `hydra-gates/` and **none under `.github/workflows/`**. All twelve
`actions/cache-poisoning/poisonable-step` alerts on `quality.yml` were created
2026-08-13 and 08-16; the branch was first pushed that afternoon. **Zero alerts
of any rule created since 09-06.**

🔑 **Check the alert's `created_at` against the branch's first push before
treating it as the PR's.** `gh api repos/<o>/<r>/code-scanning/alerts`.

⚠️ Same family as [[a-pr-check-tests-the-merge-not-your-commit]]: the
check is honest about the merge and silent about attribution. And the reflex it
provokes is the dangerous part — suppressing an alert to clear a merge, when the
alert is neither yours nor suppressible by you.

🔑 The class was the finding: twelve high-severity alerts a month old on one
file, invisible precisely because "we have many of these" makes one more read as
normal.

- 🔴🔥**A `pull_request` CHECK TESTS YOUR BRANCH *MERGED INTO* THE BASE**: the sha passed locally; `development` was red → [pr-tests-the-merge](reference_a-pr-check-tests-the-merge-not-your-commit.md).

- 🔴🔥**A QUEUED JOB HAS NO ROW IN `gh pr checks`**: not published to the rollup until it STARTS, so a peer read "no E2E row" as "E2E cannot run here" → [queued-no-row](reference_a-queued-check-is-absent-from-the-pr-rollup.md). 🔑ask the RUN's jobs.

### 🔴 A PR HEAD WITH NO QUALITY RUN AT ALL LOOKS LIKE ONE STILL WAITING (dossiq#2459, 2026-09-11)

After a push to a PR branch, `gh pr checks` sat at **4 rows** (CodeQL + merge
hygiene) for over ten minutes. The runs API, queried by the exact head SHA,
listed only `PR #2459 dynamic` and `Merge Hygiene`: **the Code Quality workflow
never fired for that `synchronize` event at all.** Not cancelled, not queued,
absent. The triggers were correct (`pull_request: branches: [development]`, no
path filter excluding the file).

🔑 A missing run and a slow run are indistinguishable from the PR page. Query
`actions/runs?head_sha=<FULL sha>` (a short sha silently returns nothing, which
fooled me once in the same investigation) and look for the workflow by NAME.

🔑 Recovery: `gh workflow run code-quality.yml --ref <branch>`. A dispatch pins
the branch's current head and has its own concurrency lane, so it runs where the
PR event did not. Its result lands on the commit, not as PR check rows, so read
it from the run, not from `gh pr checks`.

- 🔴🔥**A DISPATCHED RUN'S RESULT NEVER REACHES `gh pr checks`** (2026-09-12): openregister#3645 read `pass=6, 0 pending`, which looks complete, while its Code Quality ran as `workflow_dispatch` and FAILED (28 of 40 jobs; all six PHPUnit legs plus Quality Report red). A dispatch is not attached to the PR's rollup, so the PR shows only the handful of checks that do attach. 🔑 **Compare the check COUNT against a recently merged PR in the same repo** (47 there, 6 here) before believing a small green set, and after dispatching to escape the cancellation queue, push to the branch so a run attaches before merging. This is the third face of the same coin, after "a queued job has no row" and "no failing jobs is true of a cancelled run".

### ⚠️ FEWER CHECK ROWS IS NOW THE DESIGN, NOT A MISSING RUN (dossiq, 2026-09-12)

My standing rule is COUNT THE CHECKS, because a conflicting or unstarted PR shows
a short list and reads green. That rule now has an exception worth knowing before
it causes a false alarm: dossiq#2547 deliberately cut a PR from six PHPUnit legs
to **one**, and split E2E into **three shards**. So a dossiq PR legitimately shows
far fewer rows than last week.

🔑 The rule survives in its real form: do not count rows against a remembered
number, compare against a CURRENT green PR on the same repo, and check that the
jobs you care about are present and `pass` rather than absent.

🔑 A waiter that blocks until `rows >= 40` will now hang forever on such a repo.
Mine did. Gate on "zero pending AND the specific jobs I care about are present".

- 🔴**`gh pr view --json statusCheckRollup` CAN SERVE A JOB FROM AN EARLIER COMMIT**, so a "result" may predate your push: check `.head_sha` on the job, or list runs by workflow name. Twice in one session a `success` turned out to be `Merge Hygiene` or `Branch Protection`, not `Code Quality`.

- 🔴 **A PR UN-DRAFTED AFTER ITS RUN STAYS RED ON RE-RUN** (nc-vue #1569, 13 Oct): marking ready triggers no run, a re-run replays the draft event; the first `##[error]` (missing coverage-report) was a red herring → [draft-rerun](reference_a-pr-marked-ready-after-its-run-stays-red-on-rerun.md). 🔑read the step that exited non-zero; push to get a fresh run.

## API answers that truncate, go stale or answer a different question

- 🔴🔥**AN IGNORED QUERY PARAMETER IS A SILENT TRUNCATION — hit in TWO APIs in one day** → [ignored-param](reference_an-ignored-query-parameter-truncates-silently.md): App Store `?filter=` returns all 755 apps / 31.7 MB anyway; GitHub advisories `?page=` returns a byte-identical body (cursor in the `Link` header, 100 vs the real 277). 🔑**change the parameter and assert the RESPONSE CHANGES** — the requested item is present either way, so nothing feels wrong.

- 🔴🔥**THE JOBS API RETURNS 30 AND HIDES THE FAILURES**: buildiq read 0 failing on page 1, **9** with `--paginate` (41 jobs) → [jobs-page-size](reference_the-jobs-api-returns-30-and-hides-the-failures.md). 🔑exactly 30 = a PAGE SIZE; a run `conclusion=failure` over an all-green job list is TRUNCATION.

- 🔴🔥**JIRA ANSWERS AN UNAUTHORISED READ WITH 404, NOT 401**: a dead token printed a clean urenstaat, 0 h attributed / 9,306 h not → [jira-404](reference_jira-answers-404-not-401-so-a-dead-token-reads-as-an-untagged-year.md). 🔑probe `/myself`; `/search` is 410 Gone, use `search/jql`.

- 🔴🔥**ACTIONS STALLS ORG-WIDE WITH EVERY INSTRUMENT GREEN**: 0 in progress, 450 queued, status page operational → [actions-stall](reference_actions-stalls-org-wide-with-everything-reporting-green.md). 🔑ask when anything last COMPLETED; twice on 08-30.

- 🔴🔥**AN ALL-ZERO FLEET TALLY IS `gh`'s SECONDARY RATE LIMIT**; `gh api rate_limit` still says 5000/5000 → [gh-secondary-limit](reference_gh-secondary-rate-limit-reports-a-full-quota.md). 🔑never `2>/dev/null` the call you conclude from.

- 🔴🔥**AN EXPIRED JIRA TOKEN ANSWERS 404 "Issue does not exist" AND AN EMPTY `isLast:true` SEARCH, NEVER 401** → [jira-token-lies](reference_an-expired-jira-token-reports-404-and-empty-search-not-401.md). 🔑`jira_check_auth` FIRST; lasted 8 days.

- 🔴🔥**THE ACTIONS RUNS API INTERMITTENTLY ANSWERS A STALE PAGE**: one read named a **13-day-old** run as newest; 4 wrong fleet-green readings in a session → [stale-runs-api](reference_the-actions-runs-api-intermittently-answers-a-stale-page.md). 🔑read TWICE and require agreement; print the run id + `created_at`.

- 🔴🔥**`gh release download` EXITS 0 AND WRITES NO FILE**, and App Store `apps.json` is CDN-cached (byte-identical, missing the new release) → [verify-release](reference_verifying-a-release-reached-the-app-store.md). 🔑fetch the asset BY ID and check the byte count; the app HTML page is the fresh instrument.

- 🔴 **`gh pr view --json files` RETURNS AT MOST 100 FILES** (2026-10-05). opencatalogi spec PR #1752 changes
  117 files; the capped list showed 26 of 30 change folders and I nearly reported 4 specs missing. The
  paginated `gh api --paginate repos/<o>/<r>/pulls/<n>/files?per_page=100` showed all 30, and `changedFiles`
  said 117. 🔑 compare the list's length with `changedFiles` before reasoning about what is absent; page the
  API when it can exceed 100. Same family as [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]].

## Required contexts, rulesets, bots and dispatch lanes

- 🔴🔥**A REQUIRED CONTEXT NAMING A REUSABLE WORKFLOW'S JOB MUST CARRY THE CALLER'S PREFIX**: `Quality Report` matches NOTHING; the emitted context is `quality / Quality Report`, so every PR would sit on "Expected — waiting for status" forever → [reusable-context-prefix](reference_a-reusable-workflows-check-context-is-prefixed-by-the-caller.md). 🔑verify against an EMITTED check-run name, not the workflow's `name:`; require an aggregator only if it is `if: always()`.

- 🔴**RELEASE PRs ARE OPENED BY `github-actions[bot]`, SO THEIR CI IS GATED `action_required` FOREVER** (38 found) → [release-bot-approval](reference_release-bot-prs-need-manual-approval-every-time.md). 🔑fix the TOKEN, not the runs; `action_required` looks like a dead queue.

- 🔴🔥**A BRANCH CAN STOP RECEIVING `pull_request` DISPATCH WHILE PUSH WORKFLOWS KEEP FIRING**: shows 5 green where siblings run 43; cause unknown, a FRESH PR did NOT fix it → [pr-dispatch-wedged](reference_closing-and-reopening-a-pr-can-wedge-its-pull-request-events.md). 🔑TRANSIENT: it cleared after more pushes. `workflow_dispatch` + run the gate locally meanwhile; do NOT recreate the PR.

- 🔴🔥**A DISPATCH DOES NOT HAVE ITS OWN LANE WHEN SOMEONE ELSE DISPATCHES TOO** (2026-09-11, correcting the entry above): dossiq's concurrency group is suffixed by event name, so all `workflow_dispatch` runs on `development` share ONE lane and the newest cancels the queued one. My dispatch 34594275057 was cancelled 13 minutes later by another session's dispatch 34595362396. On a box with eight sessions, dispatching is not a way out of the queue, it is joining a second one. 🔑 Before dispatching, list recent dispatch runs; if one is already queued on the head you need, WATCH it, because dispatching again cancels theirs.

### Classic branch protection does not show rulesets (2026-09-12)

`gh api repos/<app>/branches/development/protection` reported **one** required check and no required reviews. `gh api repos/<app>/rules/branches/development` reported an org **ruleset** requiring one approving review plus four contexts on all 21 core apps.

🔑 **Ask the repository what it requires, from BOTH endpoints.** Two sessions independently reasoned about a system that was not the one running: one told Ruben twice that the dossiq queue was blocked on CI capacity and called 13 PRs "critical checks never created" when they were blocked on the ruleset instead; the other measured "all 21 require exactly one check" when humaniq, versioniq and planninq have **no classic protection at all** and are covered by the ruleset alone.

🔴 **Never require a conditionally-skipped MATRIX job.** On a docs-only PR the skipped PHPUnit matrix reports as a single **unexpanded** context, literally `quality / PHPUnit (PHP ${{ matrix.php-version }}, NC ${{ matrix.nextcloud-ref }}, ${{ matrix.database }})`; the expanded names never appear, and Playwright's shard contexts do not appear at all. Requiring any of them **deadlocks every docs-only PR permanently**, with nothing able to satisfy it. Prove a context reports on a docs-only, a PHP-only and a frontend-only PR before requiring it.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (57)

- [[land-only-heads-whose-checks-have-all-finished]]: A READY mark on a head whose PHPUnit pgsql cell (coverage guard) or Newman is still running is not landable; both finish last and both caught defects after early landings (Oct 2026)
- [[skip-ci-on-feature-branches-never-on-merges]]: Our lanes push feature branches with [skip ci] to keep the CI queue empty, but merges into development/main must NOT carry it and release runs must never be cancelled (Ruben, 23 Nov 2026)
- [[a-cancelled-check-is-not-a-failed-check]]: Superseded CI runs stay attached to the sha; counting CANCELLED as FAILURE turned ~10 healthy PRs into a fake fleet-wide outage
- [[a-check-run-can-be-in-progress-and-already-concluded]]: Reading PR check state has four distinct traps — a stale duplicate per name, status contradicting conclusion, gh pr view burning the GraphQL budget, and a rerun that silently does not happen
- [[a-ci-result-describes-the-sha-it-analysed-not-the-tree]]: phpstan named AskPersonTaskStore.php:167; the tip no longer had the defect and I called the diagnosis wrong. Three sessions hit this in three shapes in one afternoon: a sha is a question, not an answer.
- [[a-closed-prs-failing-check-still-reddens-a-live-pr]]: A check run belongs to a head SHA, not a pull request — so a CLOSED PR's failure keeps showing on a live PR that shares the head branch, and re-running it replays the closed PR's context and fails again
- [[a-concurrency-queue-holds-one-pending-run-so-pushes-still-cancel]]: cancel-in-progress:false does NOT stop push runs being cancelled: GitHub keeps at most one PENDING run per group, so a third arrival kills the second.
- [[a-conflicted-pr-gets-no-pull-request-workflow-runs]]: A PR with merge conflicts showed 4 green checks while siblings ran 49 — GitHub dispatches no pull_request workflows when it cannot compute the merge commit
- [[a-conflicted-pr-silently-gets-no-ci]]: A CONFLICTING PR runs no pull_request workflows at all — the few checks that remain look like a green tick, and reopening or pushing does not fix it.
- [[a-conflicting-pr-runs-no-workflows-and-still-shows-green-checks]]: A PR whose base moved becomes CONFLICTING, GitHub then runs ZERO pull_request workflows, and the 4 push/dynamic checks still pass so it reads as green
- [[a-continue-on-error-step-reports-success-while-failing]]: A GitHub step with continue-on-error is reported by the API as conclusion success while its log ends exit 1, so counting check conclusions cannot see it
- [[a-docs-run-that-passed-may-be-a-pull-request-build]]: gh run list -w documentation.yml -L 1" without -b/-e returns the newest run of ANY event; a pull_request run builds but never deploys, so "completed success" there says nothing about the live site. Read the push run's Deploy Documentation job instead.
- [[a-flap-diagnosis-built-on-a-sha-that-was-never-in-the-run-list]]: I called a consistent regression flaky because my own fleet sweep reported a green run at a SHA that does not exist in that repo's history, and I never checked it against gh run list
- [[a-green-run-list-can-be-all-non-quality-workflows]]: gh run list showed three completed/success runs on development and none of them was the quality pipeline — check the workflow NAME, not just the conclusion
- [[a-loop-that-continues-on-error-reports-a-blackout-as-success]]: My fleet monitor queried a workflow name that does not exist, errored on all 21 apps, `continue`d each time, and announced ALL 21 GREEN over zero measurements
- [[a-merge-sweep-can-outrun-its-own-ci]]: merging faster than CI completes makes \"green on the current head\" unreachable — the verification target moves every time you merge, and bulk-approving held runs builds a queue that starves it
- [[a-poll-loop-must-not-read-an-api-error-as-an-answer]]: When the GitHub REST limit (5,000/h, shared by every loop and agent on the token) runs out, a loop that parses `gh api` output reads the error JSON as a state and acts on it; guard every parse, and budget the pollers
- [[a-pr-can-merge-while-your-fixes-are-still-on-its-branch]]: A fleet PR was merged by another actor at an older head, taking the feature WITHOUT the four commits fixing its red checks — and closing the PR stopped `synchronize`, so no further CI ran and the branch looked idle
- [[a-pr-check-can-be-skipping-so-the-pr-cannot-prove-the-fix]]: The fleet's E2E job is `skipping` on pull_request and runs only on the development push, so an all-green PR is no evidence at all for an e2e fix.
- [[a-pr-check-tests-the-merge-not-your-commit]]: A pull_request CI check that fails while the same sha passes locally is testing your branch MERGED INTO the base, so the defect is often in the base, not your commit.
- [[a-pr-marked-ready-after-its-run-stays-red-on-rerun]]: 13 Oct 2026, nextcloud-vue #1569: a PR opened as a draft keeps a red Quality Report after it is marked ready, and re-running does not help; only a new push does
- [[a-push-runs-path-filter-can-leave-development-code-untested]]: With enable-path-filtering a development push run diffs only its own push, so code from a superseded, cancelled push run is never tested and a docs-only push skips PHPUnit even when the suite reads those files
- [[a-queued-check-is-absent-from-the-pr-rollup]]: A QUEUED job's check run is not published to a PR's statusCheckRollup until it starts, so `gh pr checks` shows no row and a job that has not begun looks exactly like one that will never run.
- [[a-queued-jobs-check-run-is-not-published-yet]]: A queued GitHub job is missing from a PR's statusCheckRollup, so "no E2E row" reads identically to "E2E never runs on a PR here".
- [[a-release-pr-cancelled-its-own-release-run]]: A concurrency group keyed on the branch alone made a push and a PR share one lane, so opening beta→main cancelled the release branch's own quality run — and it surfaced as a red aggregator, because an aggregator whose deps are cancelled reports FAILURE
- [[a-required-check-can-stay-unposted-while-its-workflow-run-is-green]]: On nextcloud-vue a required context 'quality / Quality Report' was never posted to the PR even though its Code Quality run was marked successful; the merge stays refused until the workflow is re-run.
- [[a-reusable-workflows-check-context-is-prefixed-by-the-caller]]: A required status check naming a reusable workflow's job must use the caller's \"<job-id> / <job name>\" form; the bare job name matches nothing and wedges every PR on \"Expected — waiting for status\
- [[actions-queue-stalls-with-zero-in-progress]]: GitHub Actions can queue every run with ZERO in progress for an hour while the status page says "operational" — count in_progress, not your own runs
- [[actions-stalls-org-wide-with-everything-reporting-green]]: GitHub Actions stalls org-wide with 0 runs in progress while githubstatus.com reports Actions operational, repos are public, and no incident is open — the only tell is that NOTHING has completed for N minutes
- [[an-expired-jira-token-reports-404-and-empty-search-not-401]]: An expired Jira API token makes issue GETs answer 404 "Issue does not exist" and search/jql answer an empty isLast:true page, so a dead token reads as deleted issues
- [[an-ignored-query-parameter-truncates-silently]]: Two different APIs silently ignored a query parameter — the App Store's ?filter= and GitHub's advisory ?page= — one costing 31.7MB per lookup, the other truncating a corpus to its first page.
- [[any-row-at-the-current-head-marks-a-fleet-pr-verified]]: The fleet verify lanes skip a PR whenever queue/fleet-verdicts.tsv has ANY row at its current head, whatever the verdict; a re-verify request must be keyed on the OLD head
- [[closing-and-reopening-a-pr-can-wedge-its-pull-request-events]]: One branch stopped receiving pull_request workflow dispatch entirely — push workflows kept firing, so the PR showed 5 green checks where siblings ran 43. A fresh PR did NOT fix it.
- [[cloud-routines-act-as-ruben-and-share-his-rest-quota]]: Cloud routine sessions act on GitHub as rubenvdlinde, so they share the laptop's single 5,000/hr REST quota; idle cloud polling starves local gh too
- [[compare-ci-runs-of-the-same-event-and-read-the-runs-jobs]]: Before/after CI comparisons lied four ways on 20 Sep 2026 (different trigger events, unexpanded skipped matrix jobs, reduced PR matrices, check-runs vs jobs API); compare same-event runs through /runs/<id>/jobs
- [[concurrent-gh-run-watch-exhausts-the-rate-limit]]: Several parallel `gh run watch` calls burn the REST rate limit to 0, after which EVERY gh call fails and reads as CI failure.
- [[gh-cli-reports-absence-as-success]]: Three distinct ways the gh CLI makes an absent verdict look like a passing one, and the readings that fix each
- [[gh-pr-checks-says-settled-before-a-workflow-registers]]: gh pr checks reports all-green with no pending while a workflow is still queued and has registered no checks — gate merges on the check COUNT, not the colour.
- [[gh-secondary-rate-limit-reports-a-full-quota]]: Polling many repos trips GitHub's SECONDARY rate limit; every gh call returns empty, a status tally reads all-zero, and gh api rate_limit still says core 5000/5000
- [[github-computes-mergeability-lazily]]: The first mergeable query on a PR kicks off the computation and answers UNKNOWN, so a one-shot read skips most of a batch; poll it.
- [[in-progress-is-not-green]]: I reported \"fleet at zero red\" while 13 of 18 Code Quality runs were still queued or in progress — a status read at the wrong moment, not a verdict.
- [[jira-answers-404-not-401-so-a-dead-token-reads-as-an-untagged-year]]: An expired Jira API token makes every issue read return 404, so a WBSO urenstaat reported 0 attributed hours and all hours unattributed as a clean run
- [[judging-a-pr-mid-rebase-causes-rebase-thrash]]: For a while after a dependabot force-push, gh pr checks still answers with the pre-rebase result; treating that as a failure asks for another rebase and the loop never converges.
- [[measuring-a-live-fleets-verdict]]: Two ways a fleet-verdict query lies — an unordered run list, and waiting for a quiescence that never comes.
- [[my-own-ci-waiter-read-3-of-34-checks-as-green]]: A poll loop using "no check is pending" declared a PR green off 3 registered checks when the pipeline has 34 — right after a push, the other 31 did not exist yet
- [[pr-merge-gate-reads-stale-and-uncomputed-state]]: Two GitHub API quirks broke my fleet auto-merge gate in OPPOSITE directions: `gh pr list` returns mergeable:UNKNOWN (silently skipping green PRs), and statusCheckRollup keeps STALE entries from superseded runs (blocking on a CANCELLED that no longer exists, and — once deduped naively — merging on stale green).
- [[reading-the-newest-run-compares-different-runs-between-polls]]: Polling `runs?per_page=1` returns whichever run is newest AT THAT MOMENT, so two readings minutes apart silently describe different commits. On 2026-09-08 this made me report failures on filinq, larpinq, stackiq and opencatalogi that belonged to superseded runs.
- [[release-bot-prs-need-manual-approval-every-time]]: Release PRs are opened by github-actions[bot] with GITHUB_TOKEN, so GitHub gates their CI as action_required forever. 38 runs found sitting gated across 3 apps. Fix is a PAT/App token, not approving them one by one.
- [[scholiq-development-push-runs-are-always-cancelled]]: scholiq's development branch receives release commits faster than Code Quality completes, so every push run is concurrency-cancelled — judge the merge on the PR run, not the branch run.
- [[the-actions-runs-api-intermittently-answers-a-stale-page]]: The GitHub Actions runs API intermittently returns a stale or arbitrarily ordered page, so ONE read of "the newest run" can be days old — it produced four wrong fleet-green readings in a single session.
- [[the-instrument-reported-success-four-times]]: Four separate instruments reported success or silence over a real failure in one session; the pattern and the fix shape for each.
- [[the-jobs-api-returns-30-and-hides-the-failures]]: gh api runs/{id}/jobs returns only the first 30 jobs, so a run with more can show ALL SUCCESS while its real failures sit on page 2
- [[the-release-loop-outruns-ci-so-development-is-unverified]]: 69% of fleet development push runs are CANCELLED — release merges arrive every 8–12 min while Code Quality takes 14–23, so most commits never get a verdict.
- [[the-same-sha-run-twice-settles-flaky-versus-broken]]: A red E2E on a commit you just merged looks like your regression; the same SHA run twice is the cheap experiment that tells flaky from broken, and it twice cleared a change I was about to revert.
- [[two-fix-prs-can-deadlock-each-other]]: Two PRs each failed exactly the check the other fixed, so neither could ever go green alone — and a broken linter/test hides the findings it would otherwise report, so fixing one config surfaces a second wave of failures
- [[verifying-a-release-reached-the-app-store]]: gh release download exits 0 and writes NOTHING; the App Store apps.json is CDN-cached and answers byte-identical. Verify a release at the artifact, with the app HTML page as the fresh instrument.
- [[zero-pending-is-not-a-complete-check-set]]: gh pr checks reports only checks that have REGISTERED, so a freshly opened PR can show a few green and zero pending — I merged a stable release on 5 of 36 checks because nothing else existed yet

<!-- MEMBERS:END -->
