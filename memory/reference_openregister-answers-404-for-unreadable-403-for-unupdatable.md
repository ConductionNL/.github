---
name: openregister-answers-404-for-unreadable-403-for-unupdatable
description: "OpenRegister convention: missing or unreadable object = 404 (do not reveal existence), readable but not updatable = 403, transition not allowed from the current state = 422; openregister #4242 aligned transitions"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

`ObjectsController::show()` deliberately answers 404 for both missing and read-denied. Since openregister #4242 (about 2026-10-01) transitions and `available-actions` match: missing/unreadable 404, readable-not-updatable 403, move not allowed from the current state 422. Before, `MagicMapper::findAcrossAllMagicTables()` threw `DoesNotExistException` after the RBAC re-check; not a `RuntimeException`, so it escaped every catch and surfaced as 500.

**How to apply:** new OpenRegister or leaf-app endpoints use the same mapping; a 500 on a denied action is a bug.
