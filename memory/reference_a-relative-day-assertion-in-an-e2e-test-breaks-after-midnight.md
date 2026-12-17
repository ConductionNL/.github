---
name: a-relative-day-assertion-in-an-e2e-test-breaks-after-midnight
description: "A Playwright test that asserts a relative age such as 'Verouderd 24 dagen' against seeded dates goes red when the run crosses midnight; freeze the clock in the test."
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-e2e-playwright
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

25 Oct 2026, nextcloud-vue batch 24t1b (#1876): the required Playwright check failed expecting "Verouderd 24 dagen" and got 25, because the date rolled over between seeding and assertion. development failed the same way, so it was not the batch.
Fix: freeze the clock in that test (Playwright clock / fixed now) so it passes on every date.
Sibling: a fixture dated "10 days ago" computed in milliseconds read 9 days after the 25 Oct 2026 DST change (nc-vue 24t2l), failing on development until about 4 Nov. Compute fixture dates with calendar arithmetic (setDate) or pin the clock; when a relative-age assertion fails in late October or late March, check DST first.
**How to apply:** when an e2e failure is an off-by-one in a day count or a "today/yesterday" label, check the run's wall-clock time against midnight before touching the code; any test computing relative dates from real time needs a fixed clock.

Related: [[demo-fixture-dates-must-be-offsets-not-dates]]
