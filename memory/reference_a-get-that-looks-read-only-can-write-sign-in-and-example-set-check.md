---
name: a-get-that-looks-read-only-can-write-sign-in-and-example-set-check
description: "Two 'read-only' probes on :8080 write data: the portaliq example-resident one-click sign-in (a GET that stores a portalSession object) and `example-set:install --check` (imports a required register and creates a cast organisation)."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2026-10-21.
- PQ-MEASURE used the Mijn Zuiddrecht example-resident sign-in as a probe 16 times: :8080 went from 428 to 444 portalSession objects. Each resident board measured stores one more session; Ruben approved that single write for the 29 resident boards. The compdiff guard blocks non-GET writes but cannot see this one.
- `occ openregister:example-set:install zuiddrecht --check --adopt pieter` exits 0 and writes no objects, but prints that a required register the instance lacked was imported and a cast organisation it lacked was created. It does not name them.
- A refused example-set install writes nothing, but is refused as a whole: a shared mount behind origin refuses a part (`tasks`, `watchers`, `checklist`) it does not know, and with it the whole install.
**Why:** agents treated both as safe under a "read-only on :8080" rule.
**How to apply:** when a lane is told :8080 is read-only, list sign-in endpoints and `--check` runs as writes in the brief, and get Ruben's okay once for each.

Related: [[openregister-example-set-loader]]
