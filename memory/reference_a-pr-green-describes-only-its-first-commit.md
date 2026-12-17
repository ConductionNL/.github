---
name: a-pr-green-describes-only-its-first-commit
description: pull_request types without `synchronize` pins a PR's green to its opening commit — and the sweep I ran to find it read `main` instead of `development` and produced a wholly wrong answer twice
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---

**2026-08-24.** Two lessons here. The CI bug is the small one. **The way I mis-measured it is the big one.**

## The real defect (one repo, fixed)

`.github/workflows/code-quality.yml` on **hydra** had:

```yaml
on:
  push:
    branches: [main, beta, development, feature/**, bugfix/**, hotfix/**]
  pull_request:
    types: [opened, reopened]        # <-- no `synchronize`
```

`synchronize` is the "someone pushed to an open PR" event. Without it the suite runs ONCE, at open time; every later commit merges unchecked under the first run's green tick. The push allow-list had the same shape of hole — #549 (`docs/…`) and #550 (`skill/…`) matched nothing in it. Both holes fired together: those PRs had no path to CI after their opening commit.

Found because #549 came back from `gh pr update-branch` showing **1 check where it had had 24**, nothing red. That reads as "stale failures cleared". They never ran. 🔑 **The tell was the check COUNT, not the colour** — same tell as [[a-conflicted-pr-silently-gets-no-ci]].

Fixed in **hydra#613** (types + widened allow-list). hydra was the ONLY repo in the fleet with this.

## 🔴🔥 How I got the sweep wrong — twice in one session

I swept 19 repos with `gh api /repos/{r}/contents/.github/workflows/code-quality.yml`. **No `?ref`.** The Contents API defaults to the **default branch**, which is `main` in this fleet — and this fleet works on `development`. I reported "three repos holed: openregister, opencatalogi, hydra", told two peer sessions, and one of them changed its merge discipline on the strength of it.

Re-run with `?ref=development`: **18 of 19 clean, hydra alone holed.** openregister and opencatalogi had been fixed on `development` weeks earlier — their `main` copies are simply stale, which is normal for the flow. My finding was an artifact of reading the wrong branch.

The same mistake produced a second false claim minutes later. I reported the required status check `Conflict markers and PHP syntax` on openregister/opencatalogi as a **phantom context that nothing emits**. It is emitted by `merge-hygiene.yml`, which runs on `push: ['**']` and an unfiltered `pull_request`. I missed it because I fetched that file without `?ref` too — it exists only on `development`, so `main` returned 404 and my loop concluded no workflow produced it. I then "confirmed" the phantom with `/commits/{sha}/status`, which returned `total_count: 0` — **the wrong instrument**: it reads legacy commit *statuses*, and this is a *check-run*. Two independent-looking confirmations, both wrong for the same underlying reason.

🔑 **This is the lesson I already had written down** — [[a-working-remote-url-is-not-the-current-repo-name]] carries "⚠️ the reported default branch is not where the content lives (3 repos: page only on `development`, `main` stale)" — **and I still walked into it.** Having the lesson in memory did not stop me, because I never asked which branch the API was answering about. The API did not lie; it answered a question I did not realise I was asking.

⚠️ **Always pass `?ref=` explicitly when reading repo content for a correctness claim.** A default-branch read is a silent substitution of one question for another.
⚠️ **Two confirmations that share a root cause are one confirmation.** Both my "phantom" proofs traced back to the same unpinned ref.
⚠️ `grep -c 'types:'` also false-positived on three repos whose *comments* discuss the fix. Strip comments (`sed 's/#.*//'`) before matching.

## What survived verification

🔴 **Release PRs get no quality gate.** openregister #2817 (`chore(release): 1.1.5-…`) merged 2026-08-24T07:31:32Z with **4 check-runs, all CodeQL** — no Code Quality, no Merge Hygiene — where neighbours #2816/#2813 had 45. A PR opened by the release workflow's `GITHUB_TOKEN` does not trigger further workflow runs (GitHub's anti-recursion rule). Bounded risk (version files only) but ~15 such PRs merged fleet-wide in one day. Unfixed; needs a `.github` decision.

⚠️ **"hydra's `development` has no branch protection" was my THIRD wrong-instrument call of the session, same family as the other two.** `/branches/{b}/protection` returns **404 when protection is implemented as a RULESET** rather than classic branch protection. hydra's `development` is protected — repo ruleset "Development Branch Protection" (active): `pull_request` requiring 1 approval + stale-review dismissal + thread resolution, plus `deletion` and `non_fast_forward`. openregister and opencatalogi carry the same ruleset shape AND a classic required check.

The accurate statement is narrower and still worth acting on: **hydra requires a PR and an approval, but requires NO status check** — neither classic nor via ruleset. So a merge cannot happen unreviewed, but it can happen unverified.

🔑 **Read rulesets, not just classic protection: `gh api /repos/{o}/{r}/rules/branches/{branch}` gives the EFFECTIVE rules from both systems.** The classic endpoint answering 404 means "not protected *by this mechanism*", which is not the same as "not protected" — and it says the former in the words of the latter.

openregister and opencatalogi DO require `Conflict markers and PHP syntax`, and it genuinely runs.

🔑 **Absence of failures is not evidence of passing.** `[.check_runs[] | select(.conclusion=="failure")]` returns `[]` both when everything passed and when nothing ran. Gate on `total_count > 0` for the PR's current `headRefOid` — and, for release PRs, on a *named* run being present, since 4 CodeQL runs clear a `> 0` bar.

Related: [[a-conflicted-pr-silently-gets-no-ci]], [[a-working-remote-url-is-not-the-current-repo-name]], [[the-instrument-reported-success-four-times]], [[public-repo-actions-minutes-are-free]], [[hub_ci-lies]]

## A "CI is finished" poll can finish before CI starts (2026-08-24, same session)

I armed `until [ pending_count = 0 ]; do sleep 30; done` on .github#567 and it exited reporting complete. Three checks were still `QUEUED`/`IN_PROGRESS` — **Shared-workflow guard** and **Quality Report** had not been created yet when the poll sampled.

🔑 **A check that has not been created is not pending — it is absent, and absent counts as zero.** The rollup grows over a run's life: jobs gated behind `needs:`, and workflows triggered a little later, register their check-runs only when they start. Polling "are all known checks done?" answers yes during any gap between one wave finishing and the next appearing.

Fix: require **stability**, not just completion — the same all-complete rollup twice in a row (compare the sorted `(conclusion, name)` set, not just the count, so a check appearing and another finishing cannot cancel out). Sixteen green with three not-yet-created looks identical to nineteen green.

This is the same shape as everything else in this file, applied to time rather than to branches: I asked a question about a snapshot and read the answer as being about the whole.


## The fleet version: a green run is evidence ONLY about its own sha

2026-08-27, verifying "everything is tested through Playwright E2E" across 17
apps. First pass: **all 17 green on `development`**, ~2,755 specs. True, and
misleading — for **8 of the 17** the green run described a tree 1–6 commits
behind the current head, because my own merges had moved `development` since.

    for rid in $(gh run list --repo ConductionNL/$r --workflow "Code Quality" \
        --limit 30 --json databaseId,headBranch,event \
        --jq '.[]|select(.headBranch=="development" and .event=="push")|.databaseId'); do
      # first run whose E2E job actually COMPLETED (skip cancelled/queued)
      ...
    done
    gh api "repos/ConductionNL/$r/compare/$TESTED_SHA...development" --jq '.ahead_by'

🔑**`ahead_by == 0` is the claim. Anything else means the green describes a tree
that no longer exists.**

Two failures the same day came from skipping exactly this:

- I read openregister's "latest completed development run" as green and
  concluded development was healthy. That run was from **13:12**; every run
  after the breaking merge was `cancelled` or still going. Development's phpcs
  was in fact broken.
- I read integriq's E2E as failing and nearly re-fixed it. That run **predated**
  the fix another session had already merged two hours earlier.

⚠️Cancelled runs are the trap that makes this common: a busy branch cancels its
own in-flight runs, so the newest COMPLETED run can be hours old while the
branch has moved on. Always filter to `success|failure` and then compare the
sha — never take "the latest run" at face value.

## 2026-08-28: a PR's green no longer includes E2E at all (into `development`)

🔴🔥**`.github#618` ("E2E on the promotions, not on every pull request into
development", merged 11:00) added to the playwright job's `if:`**

    && !(github.event_name == 'pull_request' && github.base_ref == 'development')

**So a green PR into `development` carries NO Playwright evidence.** The
`development` push run still runs it, so the coverage exists — it just arrives
AFTER merge, not before. Deliberate: E2E on every dev PR was measured as 31% of
2,106 Code Quality runs against a 60-concurrent-job account ceiling.

🔑**When judging a fleet PR, "all checks green" now means "green except E2E".**
Read the push run on `development` for the E2E verdict.

### The interaction it caused, and how long it took to surface

`enable-axe: true` makes gate-33 consume `tests/axe/report.json`, which ONLY the
Playwright job produces. With Playwright skipped, Hydra Gates failed every dev
PR on an app with axe enabled:

    ##[error]Unable to download artifact(s): Artifact not found for name: axe-report
    [hydra-gates] RESULT: ALL GATES PASSED — EXCEPT GATES 33, WHICH DID NOT RUN.

Fixed 2h58m later by `.github#622` ("axe enforcement follows the job that
produces its report").

### How I found it, after two wrong answers

I blamed my own `gh run rerun --failed` (disproved by `/attempts/1/jobs` — it had
skipped on attempt 1), then a config defect in the app (disproved: the branch's
`code-quality.yml` blob is IDENTICAL to development's, `enable-playwright: true`).

🔑**What settled it was diffing two runs until one variable remained.** Same repo,
one PR where Playwright ran and one where it did not:

    inputs        68 lines each, byte-identical
    job graph     32 jobs each, same names
    outcomes      identical EXCEPT `E2E Tests (Playwright)`: success vs skipped

Identical inputs and identical dependencies with a different outcome means the
cause is OUTSIDE the repo — the reusable workflow floats on `@main` and had
changed between the two runs. 🔑**When a caller pins `@main`, "nothing changed
on our side" does not mean nothing changed.** Check
`git log` on the shared workflow between the two run timestamps.

## A FLEET measurement has a shelf life of hours, not a session

2026-08-28. I measured the fleet green — **3,036 Playwright specs passing, zero
failing** — and repeated that figure for the rest of the session. On a closing
re-measure, **four apps were red**: launchpad, pipelinq, opencatalogi, dossiq.

I was not wrong when I said it. The fleet moved: other sessions merged feature
work (a dashboard that ships by default, ADR-111 demo-data seeding, a
walkthrough overlay) and each broke specs that asserted the previous world.

🔑**Never close on a carried-forward fleet number. Re-measure immediately before
any summary that states one.** In a 21-app fleet with concurrent sessions, a
green sweep is a photograph, not a state.

### Bracketing is the fastest way to attribute a new red

Worked five times today, and it beats reading code:

    for each recent push run on development:
        read the E2E job's conclusion
    find: last `success` head  ->  first `failure` head
    gh api repos/<r>/compare/<good>...<bad> --jq '.commits[]'

Often ONE commit, and its subject line names the cause:

    launchpad   c9e58089 "ship a dashboard, and let the API resolve the one …"
                -> three specs asserting the EMPTY state can no longer pass
    pipelinq    8580ceda "feat(demo): generated demo data for every schema"
                -> first-time-setup asserts NOT complete; seeding completes it

🔑**A feature landing can invalidate a test without either being wrong** — the
spec asserted a world the feature deliberately removed. Do not "fix" those
without the author: whether the empty state should still be reachable is a
product call, and a green test asserting the wrong thing is worse than a red one.

⚠️**Rule out the tempting shared cause with a control.** Four apps failing at
once looked like `@conduction/nextcloud-vue@2.21.0`, published that morning and
pinned by all four. Nine **green** apps pinned it too — hypothesis dead in one
query. See [[npm-peer-resolution-traps]] for the same discipline
applied to dependency blame.
