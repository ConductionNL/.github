---
name: a-loop-that-continues-on-error-reports-a-blackout-as-success
description: "My fleet monitor queried a workflow name that does not exist, errored on all 21 apps, `continue`d each time, and announced ALL 21 GREEN over zero measurements"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-27T11:04:43.237Z
  hub: hub_ci-run-state
  visibility: public
---

🔴🔥**A PER-ITEM LOOP THAT `continue`s ON ERROR TURNS A TOTAL BLACKOUT INTO
UNANIMOUS SUCCESS.** 2026-08-27 I armed a Monitor over all 21 fleet apps that
did, per app:

    j=$(gh run list --workflow "E2E Tests" ...) || continue
    [ -z "$j" ] && continue
    ...only NON-green states append to $out...
    [ -z "$out" ] && echo "ALL 21 GREEN"

It reported **ALL 21 GREEN**. It had measured **0 apps**.

🔑**There is no workflow named `E2E Tests` in any fleet repo.** E2E is a JOB —
`quality / E2E Tests (Playwright)` — inside the **Code Quality** workflow.
`gh run list --workflow "E2E Tests"` answers `could not find any workflows named
E2E Tests` and exits non-zero, so every app hit the `continue` and contributed
nothing. Empty `$out` is indistinguishable from "nothing was wrong".

**The check that caught it** was adding a counter and printing it:

    echo "APPS ACTUALLY MEASURED: $n / 21"     # -> 0 / 21

Real state that hour was green=7 running=4 **failing=1** unmeasured=9.

🔑**Never let "no bad news" be the success condition.** Count the items you
actually measured and assert the count. A skipped item must be its own visible
state (`RUNLIST-UNREADABLE`, `NORUN`), never silence.
🔑**Ask the instrument-if-broken question of the ERROR path too**, not only the
happy path: if every call failed, what would this print? Here: "all green".
🔑`gh run list --workflow` needs the workflow NAME or FILENAME — a job name
inside a workflow silently is not one. Confirm with
`gh api repos/<r>/actions/workflows` before trusting a `--workflow` filter, and
find jobs with `.../actions/runs/<id>/jobs`.

⚠️Corollary hit the same hour: **`.jobs` is empty while a run is `queued`**, so
"no E2E job in this run" also cannot distinguish *not scheduled yet* from *this
app has no E2E job*. Check a **completed** run before concluding absence.

See [[would-the-instrument-say-the-same-thing-if-it-were-broken]] and
[[the-instrument-reported-success-four-times]].

## Same session, second instance: a `while read` loop that ate its own input

🔴🔥**A COMMAND INSIDE `while read` CONSUMES THE LOOP'S STDIN, SO THE LOOP
PROCESSES A FEW ROWS AND THEN EXITS — REPORTING SUCCESS.** Checking 21
dependabot PRs, the loop body called `npm install` and `gh`; both read stdin,
so the loop swallowed rows 5–21 and still printed its `DONE` sentinel.

    while IFS=$'\t' read -r r n t; do ... npm install ... done < list.tsv
    # -> 4 of 21 rows processed, exit 0, "DONE" written

**The tell was a count, again:** `rows measured: 4` against a list of 21. Nothing
else in the output looked wrong — the four rows were correct, DONE was printed,
the exit code was 0.

Fix: feed the loop on a spare descriptor, and give the inner commands nothing:

    while IFS=$'\t' read -r r n t <&3; do ... </dev/null ... done 3< list.tsv

🔑**Print `processed N/EXPECTED` at the end of every batch loop.** A batch that
reports only what it found cannot distinguish "nothing was wrong" from "nothing
was examined" — the same defect as the workflow-name blackout above, in a
different shell construct.
⚠️Also seen: re-running the script while the previous instance was still alive
appended a second set of rows, giving **36 rows for 21 PRs**. Dedupe by key
before counting, and check that the unique count equals the expected count.

## Third instance, and this one was my SUCCESS CRITERION

2026-08-28. I fixed 59 `locator.click: Test timeout` failures on shillinq and
armed a monitor whose success test was **"click-timeouts == 0"**. It reported
zero. I said the fix worked.

It was zero because **NO SPEC RAN**. My own seeder change had aborted the run:

    ci-seed.sh: line 482: SERVER_DIR: unbound variable
    ::error::Seed command failed with exit 1

🔴🔥**A FAILURE-COUNT METRIC GOING TO ZERO BECAUSE THE WORK STOPPED IS
INDISTINGUISHABLE FROM ONE GOING TO ZERO BECAUSE IT WAS FIXED.** The log had no
`passed`/`failed` totals at all — that absence is the only thing that gave it
away, and I nearly did not look.

🔑**Never make "count of bad thing == 0" a success criterion on its own. Pair it
with a POSITIVE count that proves the work happened:**

    specs_executed > 0   AND   click_timeouts == 0

A monitor that cannot distinguish "clean" from "did not run" is the same defect
as the workflow-name blackout and the stdin-eating loop above — third disguise,
same session.

⚠️The regression itself is worth its own note: **I copied `${SERVER_DIR}/occ`
from a SIBLING APP's seeder (buildiq#523) where that variable is defined.**
shillinq's does not define it and runs `set -euo pipefail`, so an unbound
variable killed the whole seed. 🔑**When lifting an idiom between apps, grep the
target for every variable it references** — the sibling's context does not come
with it. shillinq's own idiom, stated in its own comments, was `./occ`.
