---
name: concurrent-example-set-installs-drop-each-others-record-entries
description: "Two example-set installs running at once each write the whole install record after every step, so the later writer erases the other run's entries and every later run recreates or collides with those objects."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

27 Oct 2026, :8080. Audit log showed two installs of `zuiddrecht` overlapping (15:55:17 to 16:00:47 created 182 objects, none kept in the record; 15:55:33 to 15:59:45 created 180, all kept). An install reads the record once and writes it whole after every step. Result: 182 orphan objects (duplicate bookings, tickets, terms) and a set case ("Kosten nieuw zwembad") that the duplicate policy refused at score 1.0 against its own lost copy, so it was "not written" in every later window. Audit rows do not name the caller, so you cannot tell who started the second run. Fix: openregister #4976.
**Why:** duplicates inflated ~200 board-vs-live items in r33 and looked like data gaps.
**How to apply:** run one install window at a time (window.sh); if an object "already exists" against the set's own twin, purge the unrecorded copy (backup first, :8080 deletes are allowed) and re-run so the set records it. `--import-job` does not cover these rows (import_job_id is NULL); purge by uuid with `--force`, and archival schemas (tickets, tasks, cases) need `--force` too.

Related: [[openregister-example-set-loader]] [[8080-is-an-example-environment]]
