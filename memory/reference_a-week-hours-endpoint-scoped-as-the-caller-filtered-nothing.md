---
name: a-week-hours-endpoint-scoped-as-the-caller-filtered-nothing
description: "humaniq GET /api/time-entries/week (PR #690) claimed to scope as the caller but TimeEntry has no authorization block, so any signed-in tenant user could read everyone's hours on any object; the fix is a host-object read check, and a 500-row cap silently undercounted weeks."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Review finding on 2026-10-22, fixed in humaniq#692 (`HostObjectAccess::canRead()`).
- `ObjectWeekHours` called `findFiltered(..., true)`, but OpenRegister's RBAC treats a schema with an empty authorization block as open to all non-private rows, and time entries are saved `_rbac:false`. So `domainObjectType` / `domainObjectRef` of a case the caller cannot open still returned names, teams and hours.
- Chosen fix: ask OpenRegister as the caller (`_rbac:true`, `_multitenancy:true`) for the host object first and answer 404 before reading any entry; malformed type or unreadable OpenRegister counts as not readable. An authorization block on TimeEntry was rejected because it changes who sees entries in payroll and timesheets too.
- Second defect: the read was capped at 500 unsorted rows with the week filtered in PHP, so a busy object returned a confident wrong total; caller-scoped reads now page through all rows (500 per page, 200-page cap).
**How to apply:** "as the caller" is only true if the schema has authorization; test with a user who cannot read the host object, and push date ranges into the query.
