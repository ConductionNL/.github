---
name: coverage-guard-fails-on-measurement-noise
description: "The fleet coverage ratchet failed a PR containing zero PHP — same source, same tests, 6 statements of run-to-run xdebug variance"
metadata:
  node_type: memory
  type: reference
  originSessionId: 60020fbd-1857-414e-a0ef-142f80c269a8
  modified: 2026-08-19T11:51:40.290Z
  hub: hub_quality-coverage-and-tests
  visibility: public
---

🔴🔥🔥 **THE COVERAGE RATCHET CAN FAIL A PR THAT CONTAINS NONE OF THE LANGUAGE IT MEASURES.**

doriath#240 (2026-08-16) changed exactly one file — `webpack.config.js`, +38/-13, **no PHP** —
and `quality / PHPUnit (PHP 8.3, NC stable34, pgsql)` went red:

```
Coverage current:    60.50%  (8303/13723 statements)
Coverage merge base: 60.55%  (8309/13723 statements)
FAIL: coverage dropped by 0.05% against the merge base.
```

The proof it is noise, not a regression:

- **denominator identical** (13723) ⇒ both runs compiled the same PHP source
- both runs report **exactly `Tests: 948, Assertions: 3051, Skipped: 1`**
- only the *covered* count moved: **8309 → 8303, six statements**

🔑 **This defeats the guard's own stated rationale.** `scripts/coverage-guard.php`'s header
argues that a MEASURED `--against` floor removes variance because "both numbers come from the
same driver in the same job, so the difference cancels". It cancels *driver* variance (xdebug in
CI vs pcov locally). It does **not** cancel **run-to-run** variance, and the guard has **zero
tolerance** — any drop at all exits 1. The header already documents an earlier 0.05% incident, but
that one was a different cause (a hand-committed `.coverage-baseline` vs a moving `development`);
the measured floor fixed *that* and left this one.

⚠️ **The guard runs in ONE matrix cell only.** doriath showed 6 PHPUnit cells: 5 green, 1 red.
That is not five confirmations against one outlier — the other five never execute the guard
(no `Coverage current:` line in their logs at all). **I nearly reasoned from "5 of 6 agree".**

⚠️ **I first read the wrong cell.** Grepping check-runs for `PHPUnit (PHP 8.3` matched
`stable33` (green) before `stable34` (red), and its log has no `##[error]` anywhere — which reads
exactly like "the failure is not real". **Select the failing cell by exact name + conclusion,
never by prefix match.**

Options considered for a fix (NOT yet decided — fleet-wide gate, 18 repos, ADR territory):
1. absolute/relative tolerance — weakens the ratchet
2. find and fix the nondeterministic tests — correct, unknown depth
3. measure head twice, take the max — costs a full suite run
4. **compare only files the PR touched** — a PR with no PHP then cannot fail; preserves strength
   where it matters

## 2026-08-19: it failed a COMMENT-ONLY PR, and the denominator said why

Option 4 (compare only files the PR touched) is now live, and it still fired on
a docblock sweep:

```
Changed files, head:  35.85%  (3173/8852 statements)
Changed files, base:  35.85%  (3173/8850 statements)
FAIL: coverage of the files this change touches dropped by 0%.
```

🔑 **Covered is IDENTICAL (3173). The denominator grew by exactly 2.** Fixing one
phpcs inline-IF as an `if/if` added two statements to a method that needs a live
DB table to execute, so both were born uncovered. True drop: 0.008% — printed as
**"0%"**, and the guard fails on it. *A guard whose message says the drop is zero
should not fail.*

**The fix was to add no statements**, not to add a test: rewritten as a
single-statement `match (true)`, which phpcs accepts (not a ternary) and phpmd
accepts (no else). ⚠️ Writing an integration test purely to satisfy the ratchet
would have been the filler-test failure mode this file already warns about.

Related: [[quality-tooling]] (the "PHPUnit FAILED with no failing test = the coverage ratchet"
note) · [[architectural-decisions-belong-in-adrs]]

## A second cause, same symptom: a STALE BRANCH BASE (2026-09-11)

dossiq#2373 changed **zero** PHP files, and the PHPUnit leg failed with
"Changed PHP files in this PR: 27 ... coverage dropped by 6.07%". Not noise
this time: `development` had moved 69 commits (64 PHP files) since the branch
was cut, and the guard's changed-file set picked up part of that, so it scored
other people's untested code against my PR.

🔑 Tell: the guard's "changed PHP files" count is non-zero on a PR whose
`git diff --name-only $(git merge-base HEAD origin/development) HEAD -- '*.php'`
is zero. Fix: MERGE `origin/development` into the branch (a hook blocks
force-push, so never rebase a pushed branch) and push. My own diff then shrank
to exactly my five files, and an nc-vue bump I had committed dissolved because
`development` had already taken it.
