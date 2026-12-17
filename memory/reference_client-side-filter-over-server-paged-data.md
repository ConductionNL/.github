---
name: client-side-filter-over-server-paged-data
description: "Filtering client-side over a server-PAGED collection silently drops rows — planix lost projects, miscounted tasks, and orphaned data on delete"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3dd900b7-657d-4118-8eb5-12fc4ba1151f
  modified: 2026-08-21T23:37:56.687Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

# A client-side filter over a server-paged collection is a silent data bug

**2026-08-22, planix `src/store/projects.js`.** `fetchProjects()` fetched the project collection and
then filtered for membership **in the browser**, with a comment explaining why the filter could not
be server-side (the `members[]` jsonb filter is PostgreSQL-only, breaks on MariaDB). Correct
reasoning — but it never passed `_limit`, and **OpenRegister pages at 20**.

Result on an instance with 31 projects: a user's own board simply **stopped appearing** in the list.
No error, no empty state, no 4xx. It was on page two, and page two was never requested.

The same defect sat on four more reads in that one file, and the other two purposes are worse than
a missing row:
- **counting** — `getTaskCount()` returned 20 for a 58-task project;
- **cascade delete** — `deleteProject()` fetched the project's tasks (max 20), deleted those, and
  left tasks 21+ as **orphans**, while every call reported success.

## The rule
**Fetch-all + filter-in-JS is only correct when the fetch really is all.** If the API pages, either
filter server-side or pass an explicit high `_limit`. The bug scales with the instance, so it
appears first for whoever has the most data — i.e. in production, not in dev.

## Two traps stacked
1. OpenRegister control params need the **underscore**: a bare `limit=` is read as a PROPERTY
   FILTER, matches nothing, and returns an EMPTY collection — the same silent disappearance one
   layer down. See [[or-gotchas]].
2. It broke the **e2e suite** too, and looked like a UI bug: the seed's own `findByTitle` ran over a
   default-paged list, never found the existing fixture, created a NEW copy every run (4 duplicates),
   and specs then failed `toHaveCount(1)`. 🔑 **A failing assertion about the UI can be a lie told by
   the fixture.**
