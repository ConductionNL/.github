---
name: phpunit-testcase-has-several-final-methods
description: "PHPUnit's TestCase makes run(), output() and more final — naming a helper after one is a FATAL error, not a failing test"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

`PHPUnit\Framework\TestCase` declares several methods **final**. Naming a private test helper after one is a **PHP fatal error** at class-load time, so the whole file dies before a single test runs — you get `Cannot override final method`, not a red assertion.

Hit three times in openregister's flow tests:
- `run()` — twice (UserTaskAgentPerformerTest, FlowRunSubjectsTest). Renamed to `executeStep()` / `newRun()`.
- `output()` — once (SeedFlowRunTriggerSubjectTest, a repair step whose `run(IOutput $output)` made `output()` the natural fixture name). Renamed to `upgradeOutput()`.

**How to apply:** a test for anything with a `run()`/`output()`-shaped API needs its helpers named for the DOMAIN, not the method under test — `executeStep()`, `newRun()`, `upgradeOutput()`. Leave a one-line `⚠️ NOT named X(): that is FINAL on PHPUnit's TestCase` comment where the natural name was taken, or the next person renames it back.

Related: [[a-phpunit-annotation-in-the-prose-errors-every-test]] — the other way a PHPUnit test file dies wholesale rather than failing.
