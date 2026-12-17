---
name: example-set-refresh-moves-dates-but-not-state-derived-from-them
description: "An OpenRegister example-set --refresh re-dates records but leaves state derived from the old dates (armed timers, priority floor, raised-by, sent flags, timeline entries), and {{date:N}} values freeze on the install day, so boards must be measured on the same weekday as the refresh."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-probe-design
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Seen 3-6 Nov 2026 on dossiq zuiddrecht set (:8080).
- `{{date:N}}` / `{{datetime:..}}` are resolved when the set is installed or refreshed; `occ openregister:example-set:install` has no `--today`, and server-side lists (end-of-day, termijn) use the server's own today. A board whose spec pins a browser clock (`--clock "@wednesday 13:00"`) only matches if the set was refreshed on that same weekday and measured the same day.
- A refresh moves dates but NOT things that fired on the old dates: dossiq-background wrote `priorityFloor`/`priorityRaisedBy`, a "Termijn overschreden" timeline entry and `notificatiesVerstuurd` on case 710d44a4 while its deadline still stood at the old date, so after refresh the case showed Urgent and an Ondergrens row. 11 cases carried the stale raise. Repair = window step: restore priority from the audit trail, clear floor and raiser, remove the timeline note (JSONL backup first).
- Task `created` was stamped at load time and the audit is append-only, so it could not be fixed afterwards; OpenRegister #5585 added `createdAt` to example-set tasks (dossiq then adds `"createdAt": "{{datetime:-2 16:20}}"`).
- Planned-flow seeding: OpenRegister #5597 gave ExampleSetFlows `applicationSlug` and `enabled` (default false); a scheduled flow then waits for its first cron date.
**Why:** a measured board mismatch looked like an app defect three times when it was stale derived state or a different weekday.
**How to apply:** before blaming the app for a date-driven board diff, check the refresh weekday vs the spec clock, and look for floor/raised/sent/timeline state written by background jobs on the old dates.

Related: [[openregister-example-set-loader]]
