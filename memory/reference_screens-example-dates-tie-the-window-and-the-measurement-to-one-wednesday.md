---
name: screens-example-dates-tie-the-window-and-the-measurement-to-one-wednesday
description: "The example sets resolve their dates from the server clock on the day they are loaded and the dossiq boards are drawn as on a Wednesday, so a :8080 window and the dossiq measurement that follows it must run on the same Wednesday."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

The example-set placeholders (`{{date:-2}}`, `{{date:+7@thu}}`) resolve against the server's "today" at install, and the dossiq boards (DqMijnWerk redrawn on Wednesday 7 Oct, DqDagAfsluiten, DqDashboard) draw a Wednesday. On 3 Nov 2026 R47-W found that moving the example dates to fit DqMijnWerk would have broken DqDashboard and DqAanMijToegewezen, which already matched; so the board changed, and the timing became the rule.
- Other date effects seen 29 Oct to 6 Nov 2026: specs filtering fixed dates (DqTaken `dueAt=2026-10-01..2026-10-31`; use `@today-12d..@today%2B8d`); two cases due the same day flipping order (add a `receivedAt asc` tie key); per-day read state (an earlier run that opens a case spoils DqDagAfsluiten for that day, so order it first); the 1st of the month has no closed cases for "Binnen termijn"; a run crossing midnight (r47, 6 Nov) dropped date-dependent cases. The 6 Nov chain waited until 00:05, refreshed, then measured.
- Before calling a lost match a regression, check the run's start and end time, weekday, read state and load.
**Why:** a window on Tuesday and a measurement on Wednesday (or a measurement restarted on Thursday) compares shifted dates with the boards and reports differences that are not real.
**How to apply:**
- Schedule the window (data load) and the dossiq measurement (r46, r47) on the same Wednesday; any time after 00:00 counts, the morning is not required (Ruben, 3 Nov 21:00: run it as early as possible).
- A measurement stopped mid-run (standby, rate limit) can only be resumed on a Wednesday, or after the example data is refreshed first.
- Pages that show "today" without example data behind them need a fixed clock in the measuring kit (DqMijnWerk got a fixed Monday clock in DQ-TOOL, 2 Nov).

Related: [[fix-deploy-then-measure-rounds]] [[screens-board-look-round6]] [[openregister-example-set-loader]] [[screens-judge-components-look-and-feel-not-data]] [[compdiff-runs-feed-the-screens-stats-page]] [[screens-match-count-reads-only-the-newest-row]] [[compdiff-exempt-only-collapses-marked-panels]]
