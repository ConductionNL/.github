---
name: wsl-stale-bind-mount-kills-postgres
description: "Docker Desktop/WSL restart left conduction-postgres unable to start — a stale hashed bind-mount proxy path became a directory, so a file-mount failed; fix is recreating the service, not restarting it"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-14T21:10:42.527Z
  hub: dev-environment
  visibility: public
---

2026-08-14. `http://localhost:8080/` was down. `docker exec ... occ status` gave
`could not translate host name "conduction-postgres" to address` — which reads as
a DNS/network problem. It was not. **The postgres container was not running at
all**, and `restart: always` had been failing to bring it back:

    Status=exited ExitCode=127 OOMKilled=false
    error mounting "/run/desktop/mnt/host/wsl/docker-desktop-bind-mounts/
      Ubuntu-20.04/bb53d6e2…" to rootfs at
      "/docker-entrypoint-initdb.d/02-init-exapps.sh":
      not a directory: Are you trying to mount a directory onto a file?

Every other container read `Up 5 minutes` — Docker Desktop had restarted the
whole VM. On that restart the **hashed bind-mount proxy path** Docker Desktop
keeps inside the WSL VM went stale for this one file mount and came back as a
DIRECTORY, so mounting it onto a FILE destination fails forever.

🔑 **The host file was fine** (`.github/docker/postgres/init-exapps.sh`, 983
bytes, a regular file). Nothing in the repo needed changing.

✅ **`docker start` cannot fix it** — the container config still holds the stale
hashed path. **Recreate the service** so Docker re-resolves the mount:

    cd apps-extra/.github
    docker compose -p openregister up -d --force-recreate --no-deps db

`--no-deps` so the eight other workstreams' `*-nc` containers are untouched. The
12 GB database is in the **named volume `openregister_db`**, which survives
recreation — verified 12 GB and 3.25M audit rows still there afterwards. Healthy
in ~50 s. **Never `down -v`.**

⚠️ **My `find` glob said the file was missing** — I searched `-name '0*init*exapp*'`
against a file called `init-exapps.sh`. A wrong glob returns nothing, and nothing
reads as "the file is gone", which would have sent me to recreate a file that
already existed.

⚠️ **`docker exec` without `-i` silently discards a heredoc** and still exits 0.
Two psql control runs produced EMPTY output that looked like a clean pass. Use
`docker exec -i`, or `-c "…"`.

⚠️ Before it died, checkpoints were taking **423 s** (normally ~20 s) and
autovacuum workers were being cancelled — the VM was I/O starved with 8 extra
Nextcloud e2e containers live. Slowness preceded the outage.

Related: [[slow-instance-was-opcache-not-the-database]] ·
[[large-db-slows-writes-and-audit-is-the-bulk]] ·
[[wsl-disk-cleanup-levers-2026-07]]

## 2026-09-15: plain `docker start` DID fix it, once the distro was up
Same error at 04:03 on BOTH `conduction-postgres` (init-extensions.sql) and `nextcloud` (zz-conduction-opcache.ini), exit 127, after a WSL/Docker Desktop restart. Twenty minutes later `docker start conduction-postgres` then `docker start nextcloud` brought both up with the files correctly mounted (`ls` of the ini inside the container worked). So the stale path is not always baked in: when Docker Desktop started before Ubuntu was ready, a later start re-resolves it. 🔑 Try `docker start` first (no recreate, no compose project to get wrong); recreate only if it fails the same way again. Expect postgres crash recovery afterwards: "the database system is starting up" with an fsync of the data dir for minutes, and Nextcloud answers 500 until it finishes.

## 2026-09-21: the recreate has a data-loss trap — `-p openregister` is NOT optional
Same failure again at 07:43 (daemon bounce; every other container `Up 5 minutes`, `nextcloud` + `conduction-postgres` both exit 127 on `zz-conduction-opcache.ini` and `01-init-extensions.sql`). This time `docker start` was NOT tried first and the recreate was run from `apps-extra/.github` **without `-p`**.

🔴 **There is no `.env` in `.github/`, so compose names the project after the DIRECTORY: `github`.** It did not reuse the stack — it began building a parallel one, and had already **created empty volumes `github_db` and `github_nextcloud`** before a container-name conflict on `conduction-postgres` aborted it. Without that conflict a BLANK Nextcloud would have booted against an EMPTY database, on the same port, looking like a successful fix. The existing stack carries `com.docker.compose.project=openregister`, set by whoever first ran it with `-p`.

🔑 Always `docker compose -p openregister up -d --no-deps --force-recreate db nextcloud`, and read the output: **`Volume … Creating` on a recreate means you got the project name wrong** — a correct recreate only ever says `Container … Recreated`. Verify after with `docker inspect nextcloud --format '{{range .Mounts}}{{if eq .Destination "/var/www/html"}}{{.Name}}{{end}}{{end}}'` → must read `openregister_nextcloud`, and `openregister_db` for the DB. Delete any stray `github_*` volumes (check `CreatedAt` is the minute you ran it, and that no container uses them).

Recovery took ~2 min, no crash recovery this time; `status.php` gave `installed:true, maintenance:false, needsDbUpgrade:false`, 75 apps enabled. Because `needsDbUpgrade` was false there was no upgrade prompt, so the [[occ-upgrade-on-a-mounted-clone-can-wipe-src]] risk never opened.
