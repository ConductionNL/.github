---
name: nextcloud-user-search-omits-the-searcher
description: "Nextcloud's user autocomplete never returns the person searching, so a user picker built on it cannot assign a task to yourself; nc-vue pickers now add the signed-in user when it matches"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Audit 2026-10-08 (pipelinq D4): user dropdowns listed Nextcloud users but never yourself. Core autocomplete deliberately excludes the current user. nextcloud-vue #1368 (released 2.71.0) adds the signed-in user first when their uid or display name matches the search (an empty search matches), and shows a stored own uid by display name. The comment @-mention search still leaves you out.

Related display trap: after saving, lists and detail pages showed the raw uid (e.g. `cluade`) while the picker showed the display name; pipelinq needed a `userDisplayName` formatter on every column/widget that shows a user field (#2322, 20 places).

**How to apply:** any custom user picker must add the current user itself; any read-only user field needs a display-name formatter, not the raw value.

Related: [[setup-wizard-and-form-rules-from-the-pipelinq-review]]
