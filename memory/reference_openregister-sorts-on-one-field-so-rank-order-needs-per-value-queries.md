---
name: openregister-sorts-on-one-field-so-rank-order-needs-per-value-queries
description: "OpenRegister sorts only by a field and a direction, so an enum rank such as 'urgent before high' cannot be requested; nextcloud-vue lists fetch each value in turn instead, which does not work for paged tables."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2026-10-15, nextcloud-vue #1550 (priority sort for pipelinq's Mijn werk): OR cannot express a custom order of enum values. The library list therefore asks for the rows of each priority in turn, each sorted by deadline, until the list is full, so the first rows are exact rather than a re-sort of one page.
Cost: a few extra requests per list. Limit: lists only; a paged table sorted by rank needs a change in OpenRegister (logged as backlog, not built).
**How to apply:** do not add a rank field to the data or re-sort one page client-side; use the library's rank sort for lists, and treat paged rank sorting as an OpenRegister feature request.
