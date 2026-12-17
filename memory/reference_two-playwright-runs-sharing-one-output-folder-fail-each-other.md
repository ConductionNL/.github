---
name: two-playwright-runs-sharing-one-output-folder-fail-each-other
description: "Two Playwright runs pointed at the same --output folder wipe each other's traces; tests then fail with ENOENT in afterAll, not on an assertion, and read as real reds."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  visibility: public
---

25 Nov 2026, launchpad e2e lane on :8076: "a finished admin tour does not start again" failed with ENOENT on a trace file in `afterAll`. No assertion failed: a second run by the same agent used the same `--output` folder, and Playwright clears that folder when it starts, deleting the first run's traces while that run was still going.

**How to apply:** give every Playwright run its own `--output` folder (for example one per shard or run id), and put that in every e2e brief. An ENOENT on a trace or attachment path is a harness clash; rerun that test on its own before treating it as an app red.

Related: [[hub_tests-runs-that-never-ran]] [[pkill-by-name-kills-other-sessions-runs]]
