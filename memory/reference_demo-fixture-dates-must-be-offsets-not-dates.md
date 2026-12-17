---
name: demo-fixture-dates-must-be-offsets-not-dates
description: "A demo dataset with absolute dates is right the day it is written and wrong every day after; and a materialised deadline cannot be written, only caused by backdating its source field."
metadata:
  node_type: memory
  type: reference
  originSessionId: ecc457a5-7782-4e05-93c5-01a7902a94e9
  modified: 2026-09-02T13:18:17.926Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Two rules for any seeded demo dataset, learned building dossiq's `dossiq:demo:seed`
(2026-09-02).

## 1. Dates are relative day offsets, never absolute

A fixture with absolute dates is correct on the day it is written and wrong every
day after. That is how **"the demo dashboard is empty again"** turns out to be a
stale file rather than a bug, and it will be debugged as a bug.

Express each row as `deadlineInDays: -21` / `startInDays: 0` / `dueInDays: 3` and
resolve them against `now` at seed time.

## 2. A materialised value cannot be written, only CAUSED

`case.deadline` in dossiq is a materialised OpenRegister calculation:

```
deadline = startDate + @ref.caseType.processingDeadline
```

Writing `deadline` directly is **silently overwritten on save**. To place a case in
the overdue bucket you must backdate `startDate` by the case type's own
`processingDeadline`:

```
startDate = (today + wantedDeadlineOffset) - processingDeadline
```

🔑 Verified live: `startDate 2026-06-21 + P56D` → `deadline 2026-08-12` = exactly
the requested 21 days overdue. Shipped `processingDeadline` values: omgevingsvergunning
P56D, subsidieaanvraag P42D, klacht-behandeling P42D, melding-openbare-ruimte P14D.

Same trap applies to `identifier` (`{year}-{sequence}`) and `isFinalStatus`
(`@ref.statusType.isFinal`) on the case schema. Do not try to write any of them.

## 3. Verify by reading the store back, never by counting the input

The seeder's `--verify-only` counts buckets by re-reading OpenRegister. A count
taken from the seed file **agrees with the seed file by construction** and proves
nothing about what the materialiser actually produced. See
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## 4. Widgets filter on `assignee`, so unassigned rows read as "no data"

dossiq's My Work, My Tasks and Task Due Reminders all filter `assignee = @me`.
The 14 pre-existing cases had **no assignee**, so those surfaces were empty even
with data present. Seed an assignee or the demo still looks broken.

Related: [[a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema]].

**Offsets also move the board's dates (29 Oct 2026):** the Zuiddrecht set stores dates relative to the install day (`{{datetime:-4 10:24}}`), while the boards were drawn on 7 Oct. :8080 installed on 28 Oct shows "24 oktober" where the board says "4 oktober 2026". That is the measuring-day effect, not a board error: do not amend one card to the live date, because the board's own header, timeline and every other Pq board then disagree. Re-measure on the install day, or move the whole date frame (a big change that is Ruben's call).
