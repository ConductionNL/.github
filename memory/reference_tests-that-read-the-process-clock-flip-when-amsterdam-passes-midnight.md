---
name: tests-that-read-the-process-clock-flip-when-amsterdam-passes-midnight
description: "dossiq date code reasons in Europe/Amsterdam while CI runs date.timezone=UTC, so tests building fixtures from new DateTimeImmutable('today') go red between 22:00Z and midnight UTC; fix with an injected clock"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

19 Sep 2026, dossiq run started 22:18:49Z: three PHPUnit tests went red (`testAHoldUntilYesterdayIsOver` and two deadline tests); the intervening merge (#3065) only touched docblocks.

- Cause: `lib/Service/CaseDateNormaliser.php` `now()` used the engine calendar zone (fallback `Europe/Amsterdam`); fixtures used the process zone, UTC.
- Decisive control, same commit: `date.timezone=UTC` gave 3 failures; Europe/Amsterdam, Pacific/Kiritimati and Asia/Tokyo all passed.
- Fix dossiq#3068: inject `ITimeFactory`; helpers `caseDatesFrozenAt()`, `clockFixedAt()`, `liveClock()`.
- Sweep: 28 test files read the wall clock; five methods in four files flip under other zones; eleven survive only because margins exceed a day (not converted).

**How to apply:** refute a merge hypothesis by reading its diff, not by timing; vary only `date.timezone` as the control; fix with a clock seam, never by moving fixture dates.

Related: [[a-relative-day-assertion-in-an-e2e-test-breaks-after-midnight]]
