---
name: parity-test-compared-one-implementation-with-itself
description: "A two-implementations-agree test can silently be ONE implementation compared with itself, when a dispatcher falls back to the other path for the test's small input"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-08-02T18:09:35.548Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

Building the live-DB verdict-parity matrix for the `private` object scope
(openregister PR#2241, 2026-08-02), the "raw SQL UNION emitter" column was
actually the **QueryBuilder emitter** — the same code as the column it was being
compared against. `MagicMapper::searchAcrossMultipleTables()` only takes the UNION
path when `count($registerSchemaPairs) > 1`; with the one pair a focused test
naturally passes, it falls back to `searchAcrossMultipleTablesSequential()`, which
uses the QueryBuilder emitter. The matrix reported perfect agreement between an
implementation and itself.

🔑🔥 **A dispatcher's fallback threshold is part of what a parity test must
satisfy.** Before trusting "path A agrees with path B", prove B actually RAN — the
fast/simple/small-input branch is exactly the one a minimal test hits, and it is
usually the branch that delegates to A.

🔑 **The positive control is what caught it.** Neutering ONE path must produce a
disagreement in ONLY that column. When I disabled the QueryBuilder predicate, the
UNION column stayed correct — which is what proved they had become genuinely
distinct. Run the control **per path**, not once: four paths, four independent
controls, each yielding a distinct attributable disagreement. A single control
cannot tell "both wired correctly" from "both the same code".

🔑🔥 **Same trap, third instance (or#2241 task 4.3): a guard is only load-bearing
in the branch where the DEFAULT would not already do the job.** Proving the OR
tenant-edge forcing took three attempts, each caught only by the control:

1. the test passed `_multitenancy_explicit => true`, which turns the organisation
   filter on by itself → passed with the forcing disabled;
2. it dropped that flag but the fixture schema's rule (`authenticated`) does not
   make `hasConditionalRulesBypassingMultitenancy()` true, so the filter applied
   "as normal" anyway → still passed with the forcing disabled;
3. only a schema whose read rule names a REAL group the caller is in reaches the
   skip-the-org-filter branch — and there the control finally behaved (row leaks
   cross-organisation when disabled).

**Ask "what would happen here if my code did not exist?" before believing a
security test.** If the answer is "the same thing", the fixture is in the wrong
branch.

Related: [[fixture-shaped-like-the-code-cannot-catch-shape-drift]] (the
same failure at the data layer), [[spec-wording-a-noop-satisfies]].

Also from this work, on attribution:

- ⚠️ **Baseline-compare by FAILING TEST NAME, never by count.** 964 errors before
  and after looked identical; failures went 8 → 11 and the name diff pointed at
  exactly the three assertions I had deliberately changed. A count hides *which*.
- ⚠️ A `docker exec` phpunit run that **times out mid-script can leave BASELINE
  files deployed** in the shared bind-mounted checkout. After any timeout,
  `diff -q` every file against the worktree before believing what is running.
- ⚠️ `set_error_handler()` inside a PHPUnit test **does not fire** — PHPUnit owns
  the handler. Not a way to get a stack trace for a PHP warning.
- ⚠️🔥 **A PR's CI runs against the MERGE with the base, not your branch.** When
  `development` broke four Code Quality jobs, or#2241 went red with violations in
  files the branch never touched — and I concluded my own commit had caused it,
  because the previous run (merged with an older, green base) had passed. **Check
  the BASE branch's own run before attributing a CI regression to yourself.** The
  tell: line-number shifts in files `git diff` says are unchanged
  (`FilterNode.php:134 → :148`) — same violation, different line means the analysed
  source is not what you think it is.
- ⚠️ openregister's phpmd gates on a **BASELINE file**, not a count:
  `phpmd lib text phpmd.xml --baseline-file phpmd.baseline.xml`. A bare `phpmd` run
  lists ~300 baselined violations and tells you nothing; I compared COUNTS
  (177 vs 180) and drew a confident wrong conclusion. psalm additionally sets
  `findUnusedBaselineEntry="true"`, so a baselined issue that STOPS occurring is
  itself an error.
