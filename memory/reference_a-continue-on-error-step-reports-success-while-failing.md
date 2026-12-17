---
name: a-continue-on-error-step-reports-success-while-failing
description: "A GitHub step with continue-on-error is reported by the API as conclusion success while its log ends exit 1, so counting check conclusions cannot see it"
metadata:
  node_type: memory
  type: reference
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-12T16:13:26.628Z
  hub: hub_ci-run-state
  visibility: public
---

Found 2026-09-12 on dossiq's E2E job, by a peer session.

The `Build additional app frontends` step carries
`continue-on-error: ${{ !inputs.e2e-skip-blocking }}`, and dossiq never sets
`e2e-skip-blocking`, so it defaults false and the step is advisory. **The API
reports that step's conclusion as `success` while its log ends `exit 1`.**

The step had genuinely failed: `npm ci` on the sibling **decidiq** checkout,
`EUSAGE` on a desynced lockfile (`@babel/core` 7.29.7 against `^8.0.1`). Steps
16 through 24 were then skipped, so `Run Playwright tests` never executed and
no HTML report was written. The gate that then complained, "no Playwright HTML
report found, skip discipline could not be measured", was telling the literal
truth about a consequence nine steps downstream, in a different repository.

🔑 **Two rules fall out, and the second is the general one:**

1. **Read WHICH STEP failed first, not the loudest annotation.** The alarming
   message names the consequence; the cause is usually earlier and quieter.
2. **A step conclusion is not a verdict when `continue-on-error` is set.**
   Every "count the checks by name" technique reads conclusions from that API,
   and this is the case it cannot see: failed, allowed to fail, reported as
   succeeded.

## The general form

**The API's `conclusion` field answers "did this satisfy the gate", not "did
the command succeed".** Four things answer that first question in ways that
read as fine while the second answer is no:

- a **cancelled** run (no failing jobs)
- a **skipped** matrix leg (reported as an unexpanded `${{ matrix.* }}`
  placeholder, so the real contexts never appear at all)
- a **`continue-on-error`** step (conclusion `success`, log `exit 1`)
- a check that was **never created** (absent reads as not-failing)

The only reliable question is the second one, and it lives in the LOG and the
EXIT CODE, not in the conclusion field.

Related: [[hub_ci-lies]], [[the-instrument-answers-about-something-adjacent]].

## The sibling case: cancelled runs have no failing jobs

Same day, same repo. 35 of 47 Code Quality push runs on `development` were
**cancelled** (74%), with no successful run after 10:55, because
`cancel-in-progress` was working correctly against a branch that ~20 merges
kept moving. "No failing jobs" is true of a cancelled run, so a mainline that
is never verified end to end reads as clean. Check `status`, not just
`conclusion`.
