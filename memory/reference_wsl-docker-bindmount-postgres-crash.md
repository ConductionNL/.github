---
name: wsl-docker-bindmount-postgres-crash
description: Dev env down (localhost:8080) after WSL/Docker restart = openregister-postgres bind-mount cache corruption; fix by recreating the container
metadata:
  node_type: memory
  type: reference
  originSessionId: f4087299-ea7d-4c53-b631-4a31a8876df6
  hub: ops-incidents
  visibility: public
---

After a WSL/Docker Desktop restart, `localhost:8080` (the `nextcloud` container) can return 000 while the container shows `Up` — because its DB, **`openregister-postgres`, exited 127** and `notify_push` crash-loops (both depend on the DB). `docker inspect openregister-postgres` shows the real cause: an OCI mount error — `error mounting ".../docker-desktop-bind-mounts/.../01-init-extensions.sql" ... not a directory: Are you trying to mount a directory onto a file?`. The **host file is fine** (`openregister/docker/postgres/init-extensions.sql`); it's Docker Desktop's WSL bind-mount **cache** that corrupted on restart. (The `SHOW VARIABLES LIKE 'max_allowed_packet'` errors in pg logs are unrelated MySQL-probe noise.)

**Fix** (no data loss — `db:` is a named volume; initdb scripts only run on empty data dir): `cd apps-extra/openregister && docker compose up -d --force-recreate --no-deps db` — recreating re-resolves the bind-mount. Then `docker restart notify_push`. Service name is **`db`** (container `openregister-postgres`); compose project = `openregister`. Wait for `pg_isready -U nextcloud` = "accepting connections"; `curl -sL localhost:8080` should 302→/login→200. Check `df -h` first only to rule out the [[nextcloud-log-flood-disk-full]] disk-full variant. Also: `/tmp` (incl. the session scratchpad) is WIPED on WSL restart — clones/builds under `/tmp/claude-*/scratchpad` vanish. See [[no-destructive-git]] — a silently-failed `cd` left a stray branch in the openregister repo once.
