---
name: openregister-count-endpoints-disagree-with-the-list-total
description: "OpenRegister's aggregation (count) endpoints read filters differently from the list endpoint: no isnull, no @self date keys, nested-only operator form and no inverse-relation filter, so badges, chips and tiles must count through the list endpoint's total."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Found 11-25 Oct 2026 matching pipelinq and dossiq to their boards; each looked like an app or data bug.
- `/aggregations/{register}/{schema}/value` (and /grouped) has no `isnull`: an "is empty" filter counts 0 while the list says 48 (dossiq Zaaktypen lenses, pipelinq "Niet toegewezen"). In manifests use `{isnull:true}`, not the string 'IS NULL'.
- It ignores `@self[updated]`, so a "Verouderd" chip counted 0 while the list filtered fine (pipelinq set `showCount: false`).
- A flat `field[gte]` sent as `filter[field[gte]]` counted 0; it reads only the nested `filter[field][gte]` (nc-vue #1590 fixed `aggFilterParam`).
- There is no inverse-relation filter anywhere: "contacts that have an open lead" (lead points at contact) cannot be filtered; `leads[ne]` returns 0. Needs an OpenRegister feature or a maintained denormalised field; do not promise it from manifest config.
- 25 Oct 2026 dossiq Cases: "Alles" read 173 over a list of 111 because counts went through aggregations, and value tabs ignored the active filters. nc-vue now counts through the list endpoint's `total` with `_limit=1` (#1521, #1531, 24t1v). Before `@myTeam` resolves, counts briefly use the literal token and show 0.
- Archival schemas (pipelinq tickets, tasks) cannot be deleted, so re-runnable seeds must upsert on a stable key.
**How to apply:** when a badge or tile disagrees with its list, compare which endpoint and filter form each used before blaming data; specs that stub only the aggregation endpoint must stub the list endpoint too.

Related: [[or-relations-and-related-widget]] [[pages-are-manifest-config-over-abstract-widgets]] [[two-sibling-endpoints-with-opposite-filter-grammars]] [[or-aggregation-dialect-silently-discarded]] [[the-isnull-filter-operator-is-dead-over-http]] [[openregister-ne-filter-drops-null-rows-use-ornull]]
