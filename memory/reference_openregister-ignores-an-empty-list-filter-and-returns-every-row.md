---
name: openregister-ignores-an-empty-list-filter-and-returns-every-row
description: "OpenRegister drops a list filter whose value is an empty array, so `field[]=` with no values returns EVERY row instead of none; a token like @myGroups that resolves to [] must block the fetch, not send it"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 996cca68-a7f2-4025-a6d0-7b37ec4d98fc.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Read from `MagicSearchHandler` on openregister development, 2026-10-10, while building the nextcloud-vue `@myGroups` filter token (nextcloud-vue#1424, dossiq#3538 "De wachtrij van uw team"):
- Repeated params `field[]=a&field[]=b` become `field IN (...)`; `field[in][]=` works the same.
- An EMPTY list is ignored entirely: the filter disappears and the query returns every row.

So a filter meant as "only my teams" leaks every team's work for a user in no group, or while the groups are still loading. nextcloud-vue 2.77.0+ handles `@myGroups` by leaving the token unresolved and not fetching until it has at least one value; a user in no team sees nothing.

**How to apply:** any app or widget that builds an IN filter from a computed list (groups, ids, assignees) must treat an empty list as "no results" itself (skip the request or render empty), never pass `[]` through. Test the empty case explicitly.

Related: [[a-filter-on-a-non-property-matches-nothing]]
