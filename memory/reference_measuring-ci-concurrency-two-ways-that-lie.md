---
name: measuring-ci-concurrency-two-ways-that-lie
description: Two plausible ways to measure GitHub Actions concurrency both gave wrong answers (53/78 and 442); only step-derived intervals measure execution
metadata:
  node_type: memory
  type: reference
  originSessionId: 72a16f3d-8307-4769-a16e-8a7b50704bf4
  modified: 2026-08-27T20:37:14.166Z
  hub: hub_ci-stale-world
  visibility: public
---

Measuring "how many jobs are running at once" across a fleet. Three methods, two
wrong, and **both wrong ones looked completely plausible and were reported before
being checked.**

**❌ Method 1 — poll every repo for in-flight jobs.** Walking 21 repositories
sequentially takes ~4 minutes, so the count **SUMS jobs that ran at different
moments**. It is a smear across a window, not a snapshot, and cannot measure
concurrency at all. It reported **53** (which happened to sit just under the 60-job
ceiling and so read as confirmation), then **78** on a later run — above the
documented cap, which is what finally exposed it. 🔑 *A number that agrees with your
hypothesis is the one to check hardest.*

**❌ Method 2 — replay `job.started_at` .. `job.completed_at`.** Reported **442**
concurrent against a 60 cap. Cause: **a job CANCELLED WHILE STILL QUEUED has
`started_at == created_at`, a real `completed_at`, and NO steps.** It never executed,
but the interval counts it as running for its entire queued life. One run
contributed 16 phantom concurrent jobs for 5.2 minutes each, and **28% of that day's
runs were cancelled**. See [[a-cancelled-check-is-not-a-failed-check]].

**✅ Method 3 — replay STEP-derived intervals.** `min(steps[].started_at)` ..
`max(steps[].completed_at)`. A job that never ran has no steps and is correctly
excluded. Over 5,108 executed jobs (all workflows, 21 repos, a 2-hour window) this
gave **peak 61, p99 57** against the 60-job Team ceiling — the account really was on
its cap. The conclusion had been right all along; two of the three ways of reaching
it were not.

🔑 **The queue-wait figure was sound and is the one that mattered.** `created_at` →
`started_at` on jobs that executed, median 28.6 min, 100% over 10 min. Verified by
checking `job.started_at` against `steps[0].started_at` — they agree to within a
second, so `started_at` is execution start, not queue entry. **The diagnosis never
depended on the concurrency number at all**; only the stated mechanism did.

⚠️ `gh pr checks` renders a **cancelled** run as `fail`. Read the latest check-run
per NAME before believing a failure — see [[a-cancelled-check-is-not-a-failed-check]].
