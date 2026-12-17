---
name: vitest-exits-1-with-every-test-green-on-an-unhandled-rejection
description: "vitest reported 1364/1364 and 1732/1732 passed yet exited 1, because one unhandled rejection or error outside a test fails the run; the cause was a load-timed-out worker handshake in an untouched spec."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  harvested_from: 04fa8868-461a-4079-b45e-0ed8f9674db5.md
  visibility: public
---

keepiq, 2026-10-03/04: #930's vitest exited 1 with every test passing; #1138's run exited 1 with 1732 of 1732 passed on one unhandled rejection, "Migration worker handshake timed out", from `tests/vitest/migration-driver.spec.js`, a file the PR did not touch. Run alone it passed 4 of 4. Under several lanes' load the async handshake missed its timeout after the test had finished, and vitest counts an unhandled error after a test as a failed run.

**How to apply:** when vitest exits non-zero, read the "Unhandled Errors" section, not only the pass count. If the error comes from a file the change does not touch, rerun that file alone and then the full suite with fewer workers before calling it a flake; if it reproduces alone, it is real.

Related: [[a-green-suite-exits-1-without-a-coverage-driver]] [[default-playwright-workers-oversubscribe-this-box]]
