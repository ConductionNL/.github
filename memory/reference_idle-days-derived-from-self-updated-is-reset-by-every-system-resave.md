---
name: idle-days-derived-from-self-updated-is-reset-by-every-system-resave
description: "A 'days idle' figure computed from @self.updated can never show a stalled case once nightly rematerialise and the example-set refresh re-save every case; dossiq now stamps `case.lastActivityAt` instead."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 27 Oct 2026 on the DqMijnTeam "Vastgelopen" card. `daysSinceActivity` was now minus `@self.updated`; the nightly `rematerialise-calculations` touched all 75 set cases and `--refresh --daily` rewrites them, so only untouched residue (the "Dakkapel Kerkstraat 12" duplicate) floated to the top.
- Decision (option b): a real activity timestamp. dossiq `case.lastActivityAt` (register.d fragment `99-case-last-activity-at.json`, case 1.58.0) is stamped by `CaseLastActivityListener` on a status move, a note, a document / customer contact / contactmoment created on the case, a completed task, or case creation. A save that leaves status unchanged does not count; a seeded value is kept; `daysSinceActivity` falls back to `@self.created`.
- Existing cases without a date sort last in Postgres; there is no backfill. Seed it relative to install day.
- OpenRegister side: `updated` also moves on background recalculation, jobs and repair steps; openregister #4698 added a "last changed by a person" timestamp (set on real edits; imports and integrations through a service account count as a person; existing records empty until edited).
**How to apply:** never derive "last activity" from `@self.updated` or any system-touched stamp; any new "stale since" metric needs its own activity field.

Related: [[object-crud-fires-only-object-events]]
