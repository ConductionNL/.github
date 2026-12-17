---
name: a-baseline-run-replays-the-base-commits-own-failure
description: A CI job that also runs the merge base reports the base's failure as the PR's, so a PR that fixes a broken base still shows red until it merges.
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴 **A COVERAGE-DELTA JOB RUNS THE SUITE TWICE: ON YOUR CODE, AND AT THE MERGE BASE. THE SECOND ONE CAN FAIL AND IT IS NOT YOURS.**

hermiq, 2026-09-19. `PHPUnit` stayed red on the PR that FIXED the failing test. Both runs were in one job's log:

- head: `OK (2102 tests, 6692 assertions)`
- merge base (`development`): `Tests: 2102, Assertions: 6684, Failures: 1`

🔑 **The tell is the line number.** The failure pointed at `…Test.php:64`, which is where the assertion lived in the OLD file; on the branch it had moved to line 88. So the failing run could not have been the branch. The other tell: 6684 vs 6692 — the 8 assertions after the failed `assertCount` in that one test.

🔑 A PR that fixes a broken base **cannot** go green on that job before it merges. Read WHICH of the two runs failed, say so on the PR, and merge on the head run.

⚠️ I spent a long time hunting a phantom: probing the real `LeafDescriptor` against both the local and `development` copies, prepending the real class ahead of the test stub to reproduce CI's precedence, and adding a logger spy so the failure would name its cause — all of it measuring the head, which was already green. **Before debugging a CI failure, confirm the failing run is the one testing your code.**

Related: [[a-continue-on-error-step-reports-success-while-failing]], [[the-instrument-answers-about-something-adjacent]].

**Sequel, buildiq #897, 2026-09-22: merging `development` into a branch changes the merge base, so the coverage-delta NUMBER is not comparable before and after.** The guard was red both times on the same cause (a feature adding statements faster than tests), but the reported drop went from -0.08% (head 83.24% of 1539, base 83.32% of 1127 statements) to -6.53% (head 83.67% of 490, base 90.20% of 102) once the new base carried a well-tested service: the "methods on both sides" sample collapsed from 1127 to 102 statements. 🔑 When comparing a delta guard across a merge, compare the sample sizes, not just the percentage. Also: list jobs with `--paginate`; a one-page read of that run missed a failing matrix job and I wrongly called PHPUnit "new".

- The same holds for risky lines, 12-13 Oct 2026, buildiq #1105. I told Ruben a PR's `@uses` fix "did not take effect" because the job log printed "1 risky test: ConnectionReporterTest.php:368". That line came from the merge-base step (`phpunit ... || true`, development's tree without the fix). The real red was the coverage guard: the change deleted a covered statement (`$appId ??= ...`). Before attributing a log line, find which step printed it.
