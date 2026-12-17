---
name: tests-never-depend-on-todays-date
description: Ruben 6 Nov 2026 - a test or golden must never depend on the current date; inject a clock or use fixed dates, a golden may not record today
metadata:
  type: feedback
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

Tests must not hang on a specific date. A golden recorded with today's date turns development red the next day, as `CalculationEvaluatorGoldenTest` did on 5 and 6 Nov 2026 (a lone letter like `x` parsed as a timezone, meaning now).

**Why:** Ruben: "tests zouden niet op een specifieke datum mogen hangen." A date-bound test fails with no code change and blocks every lane's suite.

**How to apply:** Inject a clock or use fixed dates in tests and goldens. When a golden fails only because a day passed, fix the test or the code that reads the clock, never re-record it. Related: [[sig-good-code-first-rating-second]].
