---
name: il10n-l-turns-a-datetimeimmutable-into-1970
description: "Nextcloud 34 IL10N::l() handles only a mutable DateTime; a DateTimeImmutable is cast to int and prints 1 January 1970, and an IL10N test double that calls format() hides it"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq roll-call lesson titles read "Thursday 1 January 1970", about 2026-10-04. `IL10N::l()` uses a `\DateTime` as is and casts anything else to int. The unit-test IL10N double called `->format()` on whatever it got, so all tests passed; only the movie dry run caught it.

Fix learniq #1637 (`RollCallLessons::dayName()`): pass `new DateTime($d->format(DATE_ATOM), $d->getTimezone())`.

**How to apply:** convert to a mutable DateTime before `l()`, and make IL10N fakes copy the real behaviour.
