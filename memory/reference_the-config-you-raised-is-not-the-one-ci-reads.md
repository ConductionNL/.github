---
name: the-config-you-raised-is-not-the-one-ci-reads
description: An app can ship two playwright configs on purpose; the shared workflow prefers tests/e2e/playwright.config.ts, so raising a limit in the root one changes nothing
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

The shared quality workflow looks for
`${playwright-test-path}/playwright.config.ts` FIRST and only falls back to the
repo root. An app that ships `tests/e2e/playwright.config.ts` does so precisely
so that lookup hits it — the root config often declares extra projects
(`visual`, `docs-capture`) that must not run in CI.

**So both files are deliberate.** Neither is a duplicate to delete: the root one
is what `npm run test:e2e` uses locally.

**Measured on decidiq 2026-09-05:** #1199 raised `globalTimeout` to 41 minutes
in the ROOT config and the next run still stopped at **2280s** (38 min) with 199
passed, 0 failed, and 6 tests that never ran. The run log names the winner:
`CONFIG="tests/e2e/playwright.config.ts"`.

🔑 **Read the run log for `CONFIG=` before changing any playwright limit.**

**The budget is arithmetic.** The E2E job's `timeout-minutes: 45` is hard-coded
in the shared workflow and is NOT a caller input. Measure the surrounding cost
from the job's own step timings — decidiq spent 2m25s on setup before Playwright
started and ~10s on uploads after — and set globalTimeout to what is left. A
globalTimeout inside the job cap is what guarantees a verdict: Playwright stops
and exits non-zero WITH a tally, where a cancelled job leaves nothing.

Related: [[a-pr-check-tests-the-merge-not-your-commit]],
[[read-the-exit-code-not-the-summary-line]].
