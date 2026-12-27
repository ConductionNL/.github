---
kind: code
---

## Why

On 25 Dec 2026 main was green in 4 of 20 apps, against 17 the day before. The latest run on main was the scheduled nightly `ci.yml` run, and in filinq, versioniq and planninq its only failure was Newman's `[budget]` assertions: requests over the ADR-124 request budget, with no functional failure. The nightly measures against the strict 100 ms target, and the hashed nightly slots started 9 of the 20 apps between 21:05 and 21:37 UTC, so they shared slow runners. A red main that nobody can act on hides the red that matters.

On 27 Dec 2026 Ruben decided both remedies (.github#1197): the nightly run passes the request budget as non-blocking, and the schedules are staggered so the runs stop overlapping. Pushes and pull requests keep the budget blocking.

## What changes

- `quality.yml`, step `Run Newman tests`: `NEWMAN_BUDGET_BLOCKING` is the `newman-budget-blocking` input AND the event is not `schedule`. A budget-only failure on the nightly run is a warning in the log and a line in the step summary; the counts table is unchanged. A functional failure still fails every run.
- `scripts/app-workflow-sync/render.py`: the nightly slot of each app in `fleet-apps.json` (`main-branch`) is its place in the sorted list times the window divided by the number of apps, in a window of 17:00 to 23:59 UTC (21 minutes apart for 20 apps). An app that is not listed gets a hashed minute in the same window. The weekly slots (01:00 to 05:59) do not change.
- Tests: `scripts/test-newman-budget-nightly.py` runs the shipped verdict block for each event, with a positive control, in `quality-resolve-probe.yml`; `test_render.py` checks the spacing.

## Impact

Every app's `ci.yml` gets a new nightly cron at the next workflow-sync. The budget values and the strict nightly target are unchanged; only whether a budget-only failure on the nightly turns the job red.
