---
name: docker-container-logs-are-unbounded-on-the-dev-compose
description: "The shared dev compose had no Docker log limits: conduction-postgres wrote 2.6 GB of one repeated SQL error (38 orphan magic tables missing _archived); .github #850 adds 3 x 50 MB rotation, applied only after a container recreate"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Measured 14 Oct 2026 while C: kept dropping although `nextcloud.log` was only 30 MB.

- Docker container logs had no limit. `conduction-postgres` alone held 2.6 GB, almost all the same error on every request: 38 OpenRegister magic tables lacked `_archived` (also `_frozen`, `_status`, some `_quality`).
- Container log sizes cannot be read from WSL; they live inside Docker Desktop's VM.
- `occ openregister:reconcile-magic-tables` said "No drift" because it only walks register to listed schemas; 14 of the 38 tables had no register row and 15 no schema row. Since openregister #4609 (merged 14 Oct) the tables heal their metadata columns on first use and `occ openregister:tables:reconcile --apply` also repairs orphans, without maintenance mode (it fixed 50 tables, 132 columns on :8080).
- `occ maintenance:repair` puts the shared :8080 in maintenance mode and blocks every other session; prefer the targeted command and tell other sessions first.
- .github #850 (merged 15 Oct) gives all 30 services in the shared dev compose `max 3 x 50 MB` log rotation. Existing containers only pick it up after a recreate, which stops the instance for everyone; that is Ruben's call.

**How to apply:** when C: falls without an obvious file, check container log volume (and repeating SQL errors in the postgres log) before deleting anything.

Related: [[c-drive-loss-is-wsl-vhdx-bloat]] [[a-debug-log-can-outgrow-the-disk]]
