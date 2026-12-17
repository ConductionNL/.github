---
name: a-guard-test-must-be-mutation-checked
description: A test written to guard an invariant is worthless until you have watched it fail; and a test can pass locally for the wrong reason
metadata:
  type: feedback
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

Writing the guard is not the work. Watching it fail is.

**Why:** a guard test that cannot fail reads exactly like one that passes, and the
codebase already has form here (see [[hub_tests-that-cannot-fail]]). On 2026-09-08 I
wrote five guards over new migration code and mutation-checked every one:

| mutation | test that went red |
|---|---|
| point `SecretMapper` at `keepiq_secretz` | mapper/migration table-name match |
| make the legacy-table drop unconditional | incomplete-drain keeps every table |
| ignore `skipped` when computing `allOk` | partial-drain keeps every table |
| drift one entry in the repair step's list | migration/repair list match |

Each turned green again on restore, and I diffed the file against its pre-mutation
backup to prove the restore was clean.

**A test can also pass locally for the wrong reason.** One of those tests asserted the
right thing on a bare clone and errored on all six CI legs with
`Call to a member function importFromApp() on null`. OpenRegister is ABSENT from a
standalone checkout, so the drain returned at its `class_exists` guard; CI runs the app
inside a server checkout with openregister enabled, so the guard passes and a mocked
container returns null. The fix was to make the double THROW, driving the same branch in
both environments, with the reason written into the test because the tempting
simplification is what broke.

**How to apply:** after writing a guard, break the thing it guards and watch it go red at
the expected assertion; restore and confirm green. When a test depends on whether some
optional class or app is present, force BOTH answers — declare a stub in a throwaway
bootstrap to reproduce the CI shape locally, verify, then throw the repro away
([[the-unfixed-spec-passed-locally-39-of-39-too]] is the same technique for a CI-only race).

## A RED job is not a mutation check, and a `serial` file can only be checked one assertion at a time (2026-09-11)

dossiq#2455. The proof run went red, exactly as a working mutation check should, and the red was **the wrong test**: a fourth assertion expected a finished run to be `completed` when a run ending on `openregister.end` finishes as **`stopped`**. That failure had nothing to do with the mutation. Worse, the spec file runs `serial`, so the cancel test — the one the mutation actually targeted — **never ran and reported as SKIPPED**. A skip is not a result.

🔑 **Read WHICH test failed and with what message before calling a mutation check passed.** "The job went red" is the same output whether your guard works, your fixture is wrong, or an unrelated assertion broke first.

🔑 **In a `serial` file, a failure stops the file**, so at most one assertion can be mutation-checked per run. Check them one at a time, or split the file.

Corollary the same session produced: the corrected assertion checks what the file is actually about — the run reaches a terminal state, and the ask advanced **exactly once** (never = the wake was lost, twice = the run re-walked the question) — rather than a status string that encodes how the run happened to end.

See also [[three-verifier-traps-that-fail-for-reasons-that-are-not-the-code]] for reds that are not about your code at all.

## A MUTATION CHECK HAS TWO HALVES, and I watched an agent establish only one (2026-09-11)

dossiq#2455. The agent broke the listener's guard, saw exactly one test redden with its own message, and reported the check as clean. It was not: **that test also fails on unmutated code.** On the PR head it failed with `Expected: > 60000, Received: -801`, against `-1073` under the mutation. Same failure, same shape, no mutation.

Checked across every Code Quality run on the branch that produced a result for it: **the test had never passed, once.** Three earlier runs were cancelled before it reported, which is how it stayed invisible.

🔑 **Red under the mutation proves nothing on its own.** The pair is what proves it: GREEN on correct code, RED on broken code. A test that always fails is the mirror image of a test that cannot fail, and it produces a confident "the guard works" report just as easily.

🔑 **Check the unmutated run FIRST**, and check it on the branch head, not on an older green run of a different sha. If the test has never passed, there is nothing to mutation-check yet.

🔑 A cancelled run does not report a result for the test, so "no result line" is not "it passed". Enumerate the runs and read per-test outcomes, do not sample the newest.
