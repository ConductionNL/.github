---
name: learniq-demo-dates-shift-to-the-load-week
description: "Ruben chose (about 2026-10-08) that occ learniq:example-set:load shifts every demo date so Monday 5 Oct 2026 lands on the Monday of the load's week, so today views are never empty"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq #1863. The example data is drawn on Monday 5 October 2026 (the design boards' day). Each load shifts every date in a set in whole weeks to the load week (Europe/Amsterdam). `DemoDates` does the shifting (ISO dates and date-times with wall-clock time kept across DST, ISO weeks, Dutch phrases); `ExampleSetDates` stores each set's offset. The e2e `dated()` helper turns board text into a pattern valid in any week.

**Why:** "today" views (a pupil's timetable) must never be empty in a demo.
**Trap:** OpenRegister's seed import skips existing objects, so a reload in a later week must move existing seed objects, pages and news itself; a same-week reload writes nothing.
**How to apply:** avoid real holidays in demo dates (2026 autumn holiday 19-23 Oct moved the Wilgenboom parent evening from 22 to 29 Oct).

Related: [[learniq-example-sets-are-generated-by-python-scripts]], [[school-design-programme]]
