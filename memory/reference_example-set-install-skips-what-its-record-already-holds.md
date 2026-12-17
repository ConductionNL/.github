---
name: example-set-install-skips-what-its-record-already-holds
description: "openregister:example-set:install treats anything already in its install record as done, so a changed declaration (changes, flows, tasks, counters, accounts) never reaches live and the report says 'already there' or 'written but not kept'."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Seen 27 Oct 2026 on :8080 (Zuiddrecht set, REFRESH-8d to 8g). Each of these needed its own openregister fix; check for the same shape before blaming data.
- A recorded change whose declaration moved on was skipped ("Change ...: already there") even with `--refresh`. Cause: `ExampleSetChanges::writtenAgain()` and `refresh()` compared live value and recorded `new` with `===` / `json_encode`, and Postgres jsonb reorders object keys, so equal values read as "somebody's edit". Fixed in openregister #4961 (compare with `sameAs()`).
- Flows were not in the refreshed parts and the installer set the refresh flag after the flows step; a refresh now updates a held flow in place, same uuid, stays switched off (#4980). Demo flows are always stored off on purpose.
- A recorded task whose uuid no longer exists hit `or_tasks_key_uniq` because the row with the same key was already there; install now adopts it (#4970). Same PR: a service account that exists but is not seen yet returns ALREADY_EXISTS and is adopted. `--adopt=<uid>` also exists for `--check`.
- App-config counters (`pipelinq ticket_reference_counter`): the app moves the value, so read-back differs ("written but not kept"). New entry option `atLeast: true` (#4972), and a recorded entry written before that option is re-applied to the floor (#4974).
**Why:** a green `--check` and an exit code 2 with "not kept" lines can hide that live still holds the OLD declaration.
**How to apply:** after a refresh window GET the object (e.g. the case type's `fieldRoleRules`) and compare with the declaration; read the report lines "refreshed" vs "already there". Fields the live schema lacks are not refused by `--check`; they only show as "not kept" after a real install.

Related: [[openregister-example-set-loader]]
