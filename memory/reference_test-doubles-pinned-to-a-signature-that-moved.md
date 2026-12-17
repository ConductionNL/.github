---
name: test-doubles-pinned-to-a-signature-that-moved
description: "18 tests across 2 apps were red because their doubles pinned a signature or a lookup that moved — and every failure named the production subject instead. The four shapes, and the one that reported a security hole that did not exist."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-14T08:13:56.054Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

2026-08-13. openconnector #1242/#1241, openregister #2467/#2472/#2473/#2474.
18 tests fixed across two apps; every one was pinned to a SHAPE of the code
rather than to its behaviour.

## 🔑🔥🔥 THE FAILURE NEVER NAMES THE DOUBLE

    Failed asserting that exception of type "Error" matches expected
    exception "DoesNotExistException"
      lib/Service/SynchronizationContractService.php:84   ← production
      lib/Service/SynchronizationContractService.php:120  ← production
      tests/Unit/…ContractServiceTest.php:142             ← the test

The cause was in `tests/stubs/`, which appears in NO frame. That is why 20
tests sat red across three CI runs and were read as "the sync tests are flaky".
🔑 **When several unrelated suites go red at once, suspect a shared double
before suspecting the subjects.**

## The four shapes, all the same disease

1. **A named argument needs the parameter to EXIST, not to be in position.**
   openconnector's stub docblock tolerated known drift because "callers use
   named args so ORDER is not load-bearing" — right, and one step short. The
   moment openregister added `$_audit`, PHP raised
   `Error: Unknown named parameter $_audit`. ✅ Fix: APPEND the parameter last —
   keeps positional `willReturnCallback` closures working while the name
   resolves.

2. **`willReturnMap` matches the FULL argument list.** MergeServiceTest listed
   8 inputs for a 9-parameter `find()`; every row missed, `find()` answered
   null, and the test failed as `Object "from-uuid" was not found` — reading as
   a broken merge.

3. **A parameter inserted in the MIDDLE shifts every later slot.**
   `$_validation` went in at position 9, so a positional closure's slot named
   `$uploadedFiles` received `$_validation` and the slot named `$currentUser`
   received `$uploadedFiles` (null). 🔑 **The closure reads the WRONG ARGUMENT
   UNDER THE RIGHT NAME**, and the assertion blames the acting user.

4. **PHPUnit PADS a callback's positional list with the DEFAULTS of every
   declared parameter** — not only what the caller supplied. EventServiceTest's
   comment asserted the opposite and pinned the whole arity; appending two
   parameters broke it while its subject was untouched. ✅ assert the SLOTS
   (`array_slice`), never the arity.

⚠️ A stub FILE that nothing `require_once`s is a stub that does not exist —
openconnector's bootstrap registers each one by hand.

## 🔴🔥🔥 A STALE MOCK REPORTED A SECURITY HOLE THAT DOES NOT EXIST

`testBulkUpdateRowAgainstAppendOnlySchemaIsRejected` failed with an update row
sailing through the appendOnly gate — **exactly what a real immutability bypass
looks like.** Measured instead of assumed, with a probe at the gate:

    uuid='11111111-…' action='create' appendOnly=true

The gate is INTACT and fires on `update`; the row was never classified as one.
The test mocked `find()`, now only the per-row FALLBACK. `prefetchExistingRows()`
runs first via `findObjectsByUuidsInRegisterSchema()`; an unmocked mapper
answers `[]`, which the classifier reads as a **successful probe that found
nothing** → `create`. 🔑 **A test mocking a superseded lookup does not fail
loudly — it silently exercises the other branch and reports the safeguard
missing.**

⚠️ What the probe did NOT find, filed as openregister#2473:
`resolveSafeguardActionForRow()` catches `\Throwable` and returns `'create'`, so
a swallowed lookup error becomes "this object is new" and **skips the appendOnly
gate for real**. The failure converts an UNKNOWN into the PERMISSIVE answer.

## 🔑🔥 LOCAL AND CI ARE DIFFERENT LAYERS — ONLY THE DELTA TRANSFERS

    openconnector   local 91 → 80   CI 20 → 9     (same 11 fixed)
    openregister    local 47 → 40   CI  7 → 0     (same 7 fixed)

Absolute counts differ wildly because CI has a Nextcloud root and a local
checkout has stubs. I briefly read "73 errors locally" as a catastrophic
regression by comparing it to CI's 20 — it was against a 91 baseline and was an
improvement. **Diff the failing set BY NAME, before and after, in the same
environment.** `comm -13` for "newly broken" is the check that matters.

Same trap on psalm: locally it reported 2 errors, NEITHER of which CI reports,
including a "stale" baseline entry CI still needs. **Only change what CI named.**

## ⚠️ Merging over a failure MY OWN change caused

I merged openregister#2467 and only then found it introduced 3 phpmd violations
(a long comment took a method to 106 lines; two guards took another to
cyclomatic 11 / NPath 300). Fixed in #2471 by SPLITTING, not suppressing, with a
positive control: phpmd reproduces all three against the merged file and reports
nothing against the fix. 🔑 **Run the app's own quality gates on a PR before
merging it, not just its tests.**

## 🔴🔥🔥 IT CAME BACK — SAME STUB, SAME LINE, THREE DAYS LATER

2026-08-14: `Unknown named parameter $_audit` at
`SynchronizationContractService.php:84` again — 11 red tests. The stub had been
repaired for the METHODS that drifted in the 08-13 sweep; the perf work then
added `_audit` to a DIFFERENT method (`find()`) and introduced a call to
`saveObjects()`, **which the stub did not declare at all.**

🔑 **A stub is a standing liability, not a one-time repair.** Every cross-app
signature change re-opens it, and the failure always names the production file.
⚠️ **A method MISSING from the stub fails identically to a parameter missing** —
same "Unknown named parameter" message — so the fix reads as "add a parameter"
when it is really "add the whole method".

🔑 The tell that it is the stub and not the caller: the production signature is
RIGHT. Check `lib/` first — `find()` genuinely had `_audit`, so the caller was
correct and only the double disagreed.

⚠️ **Nobody ran the suite.** These went red with the perf commits and sat there.
A perf change that touches a cross-app call path needs the CONSUMER's suite run,
not just the producer's.

Related: [[or-flow-node-traps-that-report-completed]],
[[a-flag-that-was-never-set-suppressed-6-tests]],
[[flow-suspend-resume-existed-with-one-consumer]].
