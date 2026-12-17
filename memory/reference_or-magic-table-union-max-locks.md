---
name: or-magic-table-union-max-locks
description: "OpenRegister object queries 500 with \"out of shared memory\" — raise Postgres max_locks_per_transaction"
metadata:
  node_type: memory
  type: reference
  originSessionId: bf1a3445-e04f-4597-af20-cf46ba88f53d
  hub: ops-incidents
  visibility: public
---

OpenRegister's `MagicMapper::findMultipleAcrossAllMagicTables` does a UNION across **every** magic table. In a dev DB that has accumulated many registers/schemas (this instance had **3143 public tables**), that single query needs one lock per table and blows past Postgres default `max_locks_per_transaction = 64` → `SQLSTATE[53200]: out of shared memory / HINT: increase max_locks_per_transaction`. Every OR object query then 500s (dashboard, index pages, and any app calling ObjectService — e.g. procest `/api/manifest`), and Postgres can crash out (container exits).

Symptom chain observed 2026-07-07: OR object query 500 → `conduction-postgres` container stopped → NC served 404/HTML for OR+procest routes → after `docker start conduction-postgres`, apps still missing from `occ app:list` until `docker restart nextcloud` cleared stale opcache/registry.

Fix (non-destructive, persists via postgresql.auto.conf):
```
docker exec conduction-postgres psql -U nextcloud -d nextcloud -c "ALTER SYSTEM SET max_locks_per_transaction = 1024;"
docker restart conduction-postgres     # then wait for ready
```
Superuser is the `nextcloud` role (NOT `postgres`, which doesn't exist here); `oc_admin` is not superuser and gets "permission denied to set parameter". DB host `conduction-postgres` is on `conduction-network` (the `nextcloud` dev container's network). See [[dev-container-topology]], [[wsl-docker-bindmount-postgres-crash]], [[openregister-disable-cascade-500]].

Platform side, 15 Oct 2026: in-cluster Postgres on Nextcloud-base also runs the default 64. Measured on the fleet image `postgres16-ext-sha-8abef67`: 1,329 tables with 9 relations each (11,963 locks) fails at 64 with `out of shared memory` and passes at 1024 (`shared_memory_size` 143 MB to 189 MB, inside the 512Mi limit). Draft Nextcloud-base #158 sets it via `values/db/postgres.yaml` `postgresql.primary.extendedConfiguration`; every in-cluster Postgres restarts once.
