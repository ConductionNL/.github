---
name: a-haal-centraal-name-is-an-object-so-label-chains-render-object-object
description: "A person record's name is a structured Haal Centraal block, so a hand-rolled first-truthy-key label chain shows [object Object]; use the shared display-name helper"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Sep 2026 (nextcloud-vue, fix shipped in 2.42.0): a dossiq case filed from a contact appeared to have "no requester". The field mounted and the payload carried the UUID; only the label was wrong. The dialog's label chain took the first truthy key (`name`, an object) and painted `[object Object]`; the delete dialog asked "permanently delete [object Object]?". `@self.name` was in the chain, four candidates too late. The shared display-name helper asks the right key first and type-checks it.

**How to apply:** never hand-roll a label fallback chain; use the shared display-name helper. An `[object Object]` symptom means "wrong key type", not "missing data".
