---
name: a-concurrency-queue-holds-one-pending-run-so-pushes-still-cancel
description: "cancel-in-progress:false does NOT stop push runs being cancelled: GitHub keeps at most one PENDING run per group, so a third arrival kills the second."
metadata:
  node_type: memory
  type: reference
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T15:08:01.585Z
  hub: hub_ci-run-state
  visibility: public
---

The shared `quality.yml` sets, deliberately and with a long comment:

    concurrency:
      group: quality-${{ github.ref }}-${{ github.event_name }}
      cancel-in-progress: ${{ github.event_name != 'push' }}

so a push to `development` is exempt from cancellation. **Push runs are
cancelled anyway.** Measured on dossiq's last 20 `development` push runs,
2026-09-08:

    cancelled  14      completed/failure  5      still running  1

🔑 **`cancel-in-progress: false` only stops the NEW run killing the RUNNING one.
GitHub still keeps at most ONE pending run per group**, so when a third arrives,
the pending second is cancelled. Merges land every few minutes and a run takes
14-23, so pending runs are cancelled in turn, forever.

⚠️ **The tell is a run with ZERO jobs.** A cancelled run whose `jobs` array is
empty and whose `updated_at` equals the next push's `created_at` never started.
`gh run view <id> --json jobs` returning `total_count: 0` is the signature.

**What it costs:** a cancelled run is not a failure and not a pass, it is NO
VERDICT, and it renders as "nothing wrong here" in every summary that counts
failures. On dossiq this hid 23 red E2E tests for hours, including a defect that
made EVERY status transition answer 500 for real users.

✅ **The fix is not to fight the cadence.** `.github` #717 runs E2E on the
pull_request into `development` as well, where the run has its own lane keyed by
the PR ref and reaches a verdict before the merge. `release/` and `sync/`
branches stay exempt (23 of 60 open PRs, and they carry only version strings);
dependabot branches deliberately DO run it, because a dependency bump is exactly
where a browser-observable break appears.

Related: [[a-green-development-may-simply-not-have-run]] is the same hazard
read from the other end. Reversing #618 needed its reasoning read first — it
deferred E2E for a real 60-concurrent-job queue problem, and that half still
stands, which is why only the bot lanes stay deferred.

## 🔑 TWO CONSEQUENCES THAT ONLY SHOW UNDER A HIGH MERGE RATE

Observed 2026-09-09 on dossiq, where **twelve consecutive `development` pushes**
were cancelled or left queued and the last push to produce any result was hours
earlier. Every comparison made that night was against a stale or absent baseline,
by several agents independently, before anyone noticed.

**1. A defect merged mid-burst is never tested in isolation.** The queue keeps one
pending run per group, so each merge supersedes its predecessor's verdict and the
surviving run is always for whatever landed LAST. Merge five changes in ten
minutes and exactly one commit is measured: the fifth, carrying all five.
Bisecting afterwards has nothing to bisect against.

**2. A cancelled run and a passing run look the same in a PR rollup**, unless you
resolve the run for the specific SHA and read its conclusion. The rollup shows
the checks that exist, and a superseded run contributes none.

🔑 **The tell is a run with ZERO jobs.** A queued run has no job rows at all,
which is indistinguishable from a run that decided to test nothing:

    gh run view <id> --json jobs --jq '.jobs|length'    # 0 == never started
    gh run view <id> --json status,conclusion           # queued vs cancelled

🔑 **A run that has STARTED is safe.** `cancel-in-progress` is false for pushes,
so once jobs exist a later merge cannot take it. The practical move when you
actually need a baseline: **stop merging until the pending run picks up jobs**,
then resume. Minutes, not hours, and it is the only way to get a verdict during
an active burst.

⚠️ Do NOT generalise this into "merging cancels running work" — I did, told three
agents and a peer session to stop merging on that basis, and was wrong. Nothing
in flight is lost. What is lost is each commit's own run, while it is still
queued. → [[the-e2e-suite-outgrew-its-own-global-timeout]]
