---
name: a-truncated-playwright-run-reports-unreached-files-as-skipped
description: Playwright hitting globalTimeout labels never-reached spec files "(N skipped, 0 executed)", which reads as deliberate skipping rather than a truncated run.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

A Playwright run that stops at `globalTimeout` prints every spec file it never
reached as `<file>.spec.ts (N skipped, 0 executed)`. That is the SAME wording a
genuinely skipped file gets. On dossiq 2026-09-08 this made 54 spec files look
like a deliberate exclusion list when the truth was that the suite ran out of
clock.

🔑 **Read the tally, not the file list.** `Running 371 tests using 1 worker`
against `24 failed / 10 skipped / 73 passed` accounts for 107. The missing 264
never started. The proof line is near the END of the job log, far from the
tally:

```
Timed out waiting 2280s for the test suite to run
```

🔑 **`did not run` is printed LAST, after `passed` and `failed`.** Until it is
zero, passed/failed describe a PREFIX of the suite. A failure list taken from a
truncated run is not the suite's failure list, and specs that would have failed
look identical to specs that passed.

Consequence that cost real time: 24 failures were extracted, deduplicated and
grouped from a truncated run, and the sibling test on the same widget
(`dashboard-tiles.spec.ts`, asserting the same `deadlines` View all) appeared to
PASS. It had not run at all.

Fixing red tests does not close a truncation gap. On dossiq, 17 fixed failures
bought 17 more tests attempted while the suite grew by 28. Worker count is the
lever: 1 worker reached 144 verdicts, 3 reached 282, 4 reached 309. See
[[the-config-you-raised-is-not-the-one-ci-reads]] for WHICH config CI reads
before changing a worker count, and [[a-red-e2e-job-that-never-started-playwright]]
for the other shape of a tally that is not there.
