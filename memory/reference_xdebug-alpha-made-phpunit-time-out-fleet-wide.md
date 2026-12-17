---
name: xdebug-alpha-made-phpunit-time-out-fleet-wide
description: "From 2026-09-10 every openregister PHPUnit leg hit the 45-min cap: setup-php began installing Xdebug 3.6.0alpha1 (unpinned `coverage: xdebug`), ~12x slower, fleet-wide"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3c98978c-1e81-4e0d-b0d4-ee3091decb66
  modified: 2026-09-11T03:09:26.487Z
  hub: hub_ci-local-verdicts
  visibility: public
---

# An unpinned Xdebug alpha made every openregister PHPUnit leg time out

**Symptom.** `quality / PHPUnit (... pgsql)` shows **cancelled**, and `Quality Report`
fails at "Gate — fail when an upstream job was cancelled mid-run". Two red checks,
neither is a test result. `gh pr checks` renders the cancelled job as `fail`.

**Tell.** Duration. The shared `quality.yml` job has `timeout-minutes: 45`, so a
timeout lands at 45m16s–46m20s. A concurrency kill lands within about a minute.
Read `started_at`/`completed_at` from the jobs API before re-running anything;
re-running a timeout just burns another 45 minutes.

**Cause (measured 2026-09-11).** `shivammathur/setup-php@v2` with an unpinned
`coverage: xdebug` (ConductionNL/.github `.github/workflows/quality.yml` ~line 3391)
started installing **Xdebug 3.6.0alpha1** instead of 3.5.3 between 09-09 12:45 and
09-10 05:48 UTC (upstream tagged the alpha 09-08). Same PHP, same PHPUnit, same
suite: 3:06 → 39:22. The log's `Runtime: PHP x.y with Xdebug <ver>` line proves it.
Slowdown grows through the run (4x early, 25x late), so no single slow test.

**Blast radius.** openregister: 90 of 97 legs timed out from 09-10, every
`development` push red. PR legs are worse because they also run a merge-base
coverage pass. Other apps slowed but survived: shillinq's slowest leg went 32 →
40 min, 5 under the cap. No input on the caller can raise `timeout-minutes`
(GitHub forbids it on a `uses:` job), so the fix is in the shared workflow.

**Fix direction.** Pin Xdebug (e.g. `xdebug-3.5.3` in setup-php `extensions`) or
move to `coverage: pcov`. Raising the cap alone locks in the 12x slowdown and
the PR leg would need ~90 min.

Same family as [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]]:
an unpinned upstream in the shared workflow changes every repo at once, with no
commit in any of them.

## 🔴 RE-RUNNING AN OLD RUN DOES NOT PICK UP THE FIX (measured 2026-09-11)

After the Xdebug pin landed in `.github@main`, I re-ran the failed jobs of an
openregister PR whose PHPUnit had timed out the day before (`gh run rerun
--failed`). Thirty minutes in, PHPUnit was still running, where a leg under the
pin takes about 8. **A re-run reuses the original run's workflow resolution**,
including the reusable `quality.yml@main` as it was then, so it re-ran with the
unpinned Xdebug and headed for the same 45-minute cap.

🔑 To get the current shared workflow, start a NEW run: `gh workflow run
code-quality.yml --ref <branch>` (dispatch resolves `@main` now), a new commit,
or a close/reopen. `gh run rerun` only replays the past.
