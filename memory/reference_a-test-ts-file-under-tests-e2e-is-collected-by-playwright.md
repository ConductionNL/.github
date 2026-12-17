---
name: a-test-ts-file-under-tests-e2e-is-collected-by-playwright
description: "Playwright collects any *.test.ts or *.spec.ts under its testDir, so a unit test placed in tests/e2e breaks collection and the job reports Total: 0 tests in 0 files"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

13 Sep 2026: the shared-instance guard template (hydra#665) put a `*.test.ts` unit test inside `tests/e2e`. Playwright loaded it and launchpad's whole E2E job died while reporting `Total: 0 tests in 0 files`, which reads like an empty suite rather than a broken one. After the fix launchpad ran 184 tests.

Same lane: the guard's unit test passed locally and failed on every runner, because the guard exempts CI and a unit runner runs on CI. A test of a guard keyed on `CI`/`GITHUB_ACTIONS` must set or clear those variables explicitly.

**How to apply:** keep unit tests for E2E helpers outside the Playwright `testDir` (or add `testIgnore`), and confirm the executed test count before calling a job green.
