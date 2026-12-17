---
name: purging-test-residue-on-8080-misses-tasks-and-breaks-seed-references
description: "The :8080 object purge reaches only OpenRegister objects; probe tasks also live in CalDAV and in OpenRegister's flow-task store, purged objects can be seed references the next data load needs, and dossiq refuses to delete a case with a running statutory term."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Lessons from the R20/PURGE-27OCT purge on :8080 (30 Oct to 1 Nov 2026):
- Four "ZZPROBE" test tasks survived the object purge. They were also VTODOs in admin's CalDAV calendars (deleted via DAV, then sitting in the calendar trash bin) AND rows in OpenRegister's flow-task store. The flow-tasks API has no DELETE route (405), so those rows went by SQL with an 11-row backup, logged in RUN-THIS.md.
- The purge removed the case "Schuur Molenweg 3" that an example-set object looks up, so the next window's data load refused to install. A repair restored it, but with a new case number (2026-4881 instead of 2026-0002). Take any record an example set references off the purge list before running it.
- dossiq refuses to delete a case while a statutory term on it runs. The sanctioned route is dossiq's own complete-term API (writes an audit entry, cancels the term's timers; the GET needs the `OCS-APIRequest: true` header), then purge. Do not route around the refusal.
- The demo remover (`pipelinq:demo:seed --remove`) also removed 171 "example-records"; check the Zuiddrecht set afterwards.
- Flow tasks live at `GET /apps/openregister/api/flow-tasks`; orphan notes are comment rows; `objects:purge` reaches neither. Verify on the page, not in the purge report.
- The term guard is dossiq `CaseDeleteGuardListener` (also blocks sub-cases, legal holds and closed cases inside retention). Clean route: `POST /index.php/apps/dossiq/api/deadlines/instances/{id}/complete`, then purge; do NOT use the case `/abort` act, since retention can then hold the case. The E2E suite leaves new cases with running terms on every run.
**How to apply:** before a purge, list every store a residue item can live in (register objects, CalDAV, flow tasks, comments), cross the list against example-set references, and complete running terms first.

Related: [[ruben-authorised-npm-promotion-merges-and-purge]] [[8080-is-an-example-environment]] [[imported-openregister-flows-have-no-owner]]
