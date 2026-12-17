---
name: local-verify-then-admin-merge-when-ci-is-bottlenecked
description: "When GitHub Actions is queue-bottlenecked (which happens often on this fleet), stop waiting on CI: verify locally (gates, lint, build, unit, e2e) and admin-merge to development. Standing instruction from Ruben, 2026-09-04."
metadata:
  node_type: memory
  type: feedback
  originSessionId: cf0490cd-c7d0-4f66-8315-904cf1e22538
  modified: 2026-09-04T04:33:07.375Z
  hub: hub_git-safety
  visibility: public
---

🔴 **When the GitHub CI/CD queue is bottlenecked, do NOT wait on check runs.
Verify locally and `gh pr merge --admin`.** Standing instruction, given
2026-09-04 while moving the project WBS from pipelinq to planninq.

Ruben's words: *"the github env is botlenecked, so lets use local testing +
admin merge going foreward (even thoug that less effective then the ci/cd) we
will clearup all the code this wekend."*

**Why:** the fleet's 21 repos share one Actions allowance and the queue
saturates regularly — see the CI-queue-saturation and 08-30 CI-stall entries in
[[hub_programmes]]. Blocking on a green tick then costs hours per PR and the
session stalls doing nothing. Ruben would rather take the known, accepted risk
of a local-only verdict and sweep the fleet at the weekend than have work sit
in a queue.

**How to apply:**

1. Recognise it: runs `queued` for many minutes, or `gh run list` showing a long
   pending column. Ask once if unsure; otherwise assume it when runs do not
   start promptly.
2. Run the real checks locally FIRST, and say which ones ran:
   - `./vendor/bin/hydra-gates` (full scope — and `composer update
     conduction/hydra-gates` first, or a stale vendored package invents failures
     → [[a-stale-vendored-gate-package-invents-failures-and-hides-one]])
   - `composer check:strict` for PHP apps, `make check-strict` for Python ExApps
   - `npm run lint` / `npm run build` / `npm run test`
   - Playwright e2e against a THROWAWAY instance, never shared :8080
     → [[stand-up-a-throwaway-instance-to-run-the-e2e-suites]], [[the-dossiq-e2e-suite-refuses-to-run-against-8080]]
3. `gh pr merge <n> --squash --admin`.
4. ⚠️ **A local run is not CI.** Full-tree gates, coverage-driver-only PHPUnit
   RISKY findings and the push-only e2e job do NOT reproduce locally
   → [[phpunit-goes-red-on-risky-only-when-coverage-runs]], [[diff-scoped-gates-opened-19-of-77]]. Say plainly in the PR and in
   the report-out which checks were local-only, so the weekend sweep knows what
   to re-verify.

This does not license skipping verification — it moves it, from CI to here. An
admin merge with nothing run locally is strictly worse than waiting.

Related: [[open-the-pr-once-at-the-end]] · [[hub_git-safety]] · [[a-green-development-may-simply-not-have-run]]

- About 10 Sep 2026 Ruben refined it: "If ci/cd is a bottleneck then you may admin merge individual PRs to development and use the consolidated dev to beta merge to check all code in one go." The standing development-to-beta PR (dossiq #1860) is the one-shot verification over everything merged. Merging beta itself was still held back as a release step.
