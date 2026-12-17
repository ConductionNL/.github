---
name: a-guard-with-a-full-test-suite-and-no-call-site
description: Three guards shipped with green test suites and no caller anywhere in lib/, so every path ran past them while the suite read green; grep the class name before trusting a guard.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

# A guard with a full test suite and no call site

Found three times on 2026-09-18, in two repos, by two lanes that were not looking for it:

- filinq `RedactionReviewGate`: eleven passing tests, no caller in `lib/`. Every
  output path ran past it. Documents could leave the building unreviewed while the
  suite was green.
- openregister `LinkExposure`: its rule, its constants and its own passing suite, and
  no caller. The schema save and the render path both ignored it.
- dossiq `RuleReachRecorder::report()` (same day, earlier): nothing calls it, because
  the dispatcher builds its own private instance. I briefed a lane to build on it and
  the lane had to refuse the premise.

**Why the usual instruments miss it.** A unit test constructs the class itself, so it
proves the logic and says nothing about whether anything asks. Coverage counts the
lines as covered, because they ran, under the test. A gate or guard is exactly the
shape where this is invisible: when nothing calls a guard, nothing is refused, and
nothing being refused looks identical to nothing needing refusal.

🔑 **`git grep -l '<ClassName>' lib/` before believing a guard exists.** One line, and
it separates "the rule is written" from "the rule runs". Do it for every guard, gate,
policy and recorder you are about to build on or cite as coverage.

🔑 **Assert the wiring from the CALLER, not the guard.** The filinq fix asserts through
the runner that an unreviewed document never reaches `run()`, so deleting the guard
call reddens three "was not expected to be called" cases. A second test of the guard
itself would have stayed green through the whole outage.

Same family as [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]] and
[[a-double-that-adds-a-method-the-real-class-lacks-can-only-pass]]: the test reports
the same green as one that means something. Related: [[an-empty-rule-list-means-one-thing]].
