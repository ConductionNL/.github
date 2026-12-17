---
name: a-skip-cannot-tell-absent-from-broken
description: "test.skip(!row) answers 'never seeded' and 'the seeder should have made this and didn't' the same way, and reports the second as a pass"
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-25T22:11:15.113Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

A suite that DISCOVERS its fixtures instead of creating them has to cope with an
instance that was never seeded. There, skipping is right — the question cannot
be asked. But on a **seeded** instance a missing fixture is not an absence, it
is a **defect**: the seeder was supposed to produce it.

`test.skip(!row, 'No X seeded in this environment.')` answers both the same way,
and reports the second as a pass.

**What it cost.** learniq's talk-classroom third scenario ran **zero times** on
every green run. `Enrolment.lifecycle` DEFAULTS to `'pending'` and the seeder
never set `'active'`, so a `lifecycle === 'active'` guard matched nothing
forever. Worse, the lookup ended in `?? rows[0]`, so before that a miss returned
an **arbitrary** row and the scenario asserted against the wrong object while
still looking green. Removing the fallback turned a wrong-object pass into an
honest skip; the fixture fix turned it into an honest run.

🔑 **THE TWO CASES NEED DIFFERENT ANSWERS, SO THEY NEED DIFFERENT CODE:**

    requireFixture(row, what):
        test.skip(!SEEDED && !row, …)   // never seeded → skip
        expect(row, …).toBeTruthy()     // seeded but missing → FAIL

`SEEDED` reads the seeder's **marker file** (`.e2e-state/seeded-schemas.json`),
never `process.env` — globalSetup mutates the runner's environment and test
workers are separate processes, so the variable it set is not there to be read.

⚠️ **A TOTAL IS NOT A VERDICT.** "436 passed, 0 failed" was true and still hid a
skipped spec. Check each spec ran; a `-` line in Playwright's list output is not
a `✓`. Count what ASSERTED, not what returned green.

⚠️ **CONVERTING SKIPS TO FAILURES IS SUPPOSED TO SURFACE WORK.** If one starts
failing, seed the fixture or fix why the seeder does not produce it — putting
the skip back restores the blindness it was written to remove.

Applied fleet-wide in learniq 2026-08-25: 23 raw `test.skip(` guards across six
spec files became 25 `requireFixture()` call sites, with the helper extracted to
`tests/e2e/seeded.ts` because three specs had already grown their own copy.

Related: [[a-stand-down-is-where-defects-hide]],
[[an-unmatched-slot-renders-nothing-silently]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
