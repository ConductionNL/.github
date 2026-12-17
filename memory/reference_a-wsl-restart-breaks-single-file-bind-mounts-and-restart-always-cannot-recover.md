---
name: a-wsl-restart-breaks-single-file-bind-mounts-and-restart-always-cannot-recover
description: "After a WSL restart, Docker Desktop's cached single-file bind mounts go stale; containers exit 127 forever and restart:always cannot recover. Only a force-recreate fixes it."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

**2026-09-22: `http://localhost:8080/` was down for 40 minutes. `nextcloud` and
`conduction-postgres` both sat `Exited (127)`, and `restart: always` never
brought them back.**

The cause is not the app and not the disk. WSL restarted (`ps -o lstart= -p 1`
gave 13:37, six minutes after Nextcloud's last access-log line). Docker Desktop
resolves every host bind mount through a cache under
`/run/desktop/mnt/host/wsl/docker-desktop-bind-mounts/<distro>/<hash>`. A WSL
restart invalidates those entries, and the hash path comes back as a
**directory**. For a **single-file** bind mount that is fatal:

```
error mounting ".../docker-desktop-bind-mounts/Ubuntu-20.04/d2665c61..." to rootfs
at "/usr/local/etc/php/conf.d/zz-conduction-opcache.ini": not a directory:
Are you trying to mount a directory onto a file (or vice-versa)?
```

Both containers died on exactly this: nextcloud on
`docker/php/zz-conduction-opcache.ini`, db on `docker/postgres/init-extensions.sql`.
Directory mounts (the 35 app checkouts, the named volumes) survived untouched.

**🔑 Why `restart: always` makes it worse, not better.** The policy retries the
*existing* container, which keeps the stale mount source baked in. Every retry
fails the same way, and Docker eventually stops retrying. The stack stays down
with a restart policy that looks like it should have saved it.

**🔑 The diagnosis is one command, and the logs do NOT contain it.**
`docker logs` showed a clean `200` as its last line — no error at all, because
the container never got far enough to log. The reason lives only in:

```
docker inspect <name> --format '{{.State.ExitCode}}|{{.State.Error}}'
```

Reaching for `docker logs` first costs you the answer. **Exit 127 on a container
that was healthy a minute ago means a mount failure, not "command not found".**

**✅ The fix is a force-recreate, which re-resolves the mounts:**

```bash
cd <compose dir> && docker compose -p openregister -f docker-compose.yml \
  up -d --no-build --force-recreate db nextcloud
```

`--no-build` matters: the `nextcloud` service has a `build:` stanza, and you want
the pinned `conduction/nextcloud:34.0.0-apache-soap` that is already local, not a
fresh build that could drift (see [[occ-upgrade-on-a-mounted-clone-can-wipe-src]]). Naming the services
explicitly leaves the healthy siblings in the same project (`conduction-exapp-n8n`)
alone. Data is safe: postgres is on the named volume `openregister_db`, and
`docker-entrypoint-initdb.d` scripts only run against an empty data dir.

**⚠️ Expect exactly one 500 after the recreate, and do not chase it.** Nextcloud
comes up before postgres finishes recovery and throws
`SQLSTATE[08006] ... the database system is starting up`. It is a boot-order
race, not a fault. Verify by timestamp: one fatal at the moment of your first
poll, zero after `conduction-postgres` reports `(healthy)`. Grepping the log for
"fatal" without reading the clock reports a broken instance that is actually fine.

Green afterwards means all four: `status.php` → 200, `installed: true`,
`maintenance: false`, `needsDbUpgrade: false`. Also confirm the app mounts came
back whole (`ls custom_apps | wc -l` = 35, every one with an `appinfo/info.xml`)
— a partial mount after a WSL restart is a known separate failure that shows up
only as 404s later. Related: [[branch-switch-on-bind-mount-triggers-503]], [[dev-container-topology]].

## It recurs on EVERY WSL restart, deterministically (2026-09-23)

It happened again the next morning: WSL restarted 09:45, `:8080` dead by 10:22,
both containers `Exited (127)` on the **same two hash paths** as the day before
(`d2665c61…` for the php ini, `65e8c06c…` for the postgres init sql). The hash
is stable; what rots is the cache entry behind it. So this is not bad luck to
wait out — **budget the force-recreate as the first move after any WSL restart**,
and don't re-diagnose it: matching hashes are the fingerprint.

Recovery is ~90 seconds and needs no upgrade afterwards — a recreate does not
disturb the recorded app versions, so `needsDbUpgrade` stays `false` unless a
clone actually moved.

**The root cause is the single-file bind mount itself**, so the permanent fixes
are (a) bake `zz-conduction-opcache.ini` into `docker/nextcloud/Dockerfile`
(it already exists) and turn the postgres pair into a **directory** mount of
`docker-entrypoint-initdb.d`, which needs the files renamed `01-`/`02-` and
`init-exapps.sql` moved out, since a directory mount runs everything in it
alphabetically; or (b) a systemd **user unit** that force-recreates the stack at
boot, matching the `playwright-mcp` unit already kept in the repo. (b) touches no
shared compose file and covers any single-file mount added later.

⚠️ **The canary scare that was not one.** `MEMORY.md` arrived in context without
its `<!-- MEMORY-END -->` line and I flagged truncation. On disk the canary was
present, 19,767 bytes, 0 broken links: the **renderer strips the HTML comment**.
Check the file on disk before reporting memory loss, and confirm the entries that
left the index landed in a hub (`grep -rl <slug> hub_*.md`) — rotation and
truncation look identical from the index alone.

## The mechanism, corrected — and FIXED at the root (2026-09-25, third occurrence)

⚠️ **The title of this file is half wrong; read this section over the ones above.**
I had it as "single-file binds are staged, directory binds keep their real host
path". The second half is false. `HostConfig.Binds` showed **22 app DIRECTORY
mounts also carrying `/run/desktop/…/<sha256>` paths**. Everything gets staged.

**What actually differs is the failure when the staging area is gone:**

| bind source missing | result |
|---|---|
| destination is a **file** | auto-created as a dir → `not a directory` → **exit 127 forever** |
| destination is a **directory** | auto-created empty → mount **SUCCEEDS**, possibly **EMPTY** |

So the loud crash and the repo's long-known "app mounts come up partial after a
Docker Desktop/WSL2 restart" are **one bug with two faces**. The predictor is not
file-versus-directory as a *mount style*, it is whether the **destination inside
the container is a regular file**. The invariant to check after any compose edit:

```bash
docker inspect <c> --format '{{range .Mounts}}{{if eq .Type "bind"}}{{.Destination}}{{"\n"}}{{end}}{{end}}' \
  | while read -r d; do docker exec <c> test -f "$d" && echo "exit-127 risk: $d"; done
```

**✅ Fixed at the root in `ConductionNL/.github`**, commit `bbce4339` on branch
`fix/gate-113-…` (Ruben's call: onto the current branch, not a fresh one; not
pushed at time of writing): the three single-file binds are gone. The postgres pair
became one **directory** mount of `docker/postgres/initdb/` (`01-`/`02-` prefixes
carry the order), which is safe *only* because initdb scripts no-op on a populated
volume. The php overlay moved into `docker/nextcloud/` and is **COPYed into the
image**, because for that file an empty mount would silently re-enable JIT
(~140ms/request) with nothing in any log — a directory mount would have traded a
loud failure for a silent regression.

🔑 **A dev-image tuning file belongs in the image, not on a bind mount**, whenever
its absence is invisible. Guard it at build time so it cannot rot:
`RUN php -r 'exit(ini_get("opcache.jit") === "disable" ? 0 : 1);'` — and **prove
the guard has teeth** before trusting it. The control: the same check on the base
`nextcloud:34.0.0-apache` reports `opcache.jit='1255'` and exits 1.

⚠️ **Still unfixed and pre-existing:** the 35 app dir mounts can come up EMPTY
after a shutdown. That is the silent face, it shows as 404s/missing apps rather
than a dead site, and the same force-recreate cures it. Check
`ls custom_apps | wc -l` = 35 with every `appinfo/info.xml` present.

**Second incident, 2026-09-22 (later the same day):** nextcloud and conduction-postgres again sat `Exited (127)` on stale single-file mounts (`zz-conduction-opcache.ini`). This time a plain `docker start` on both was enough, with no force-recreate, because the `docker-desktop` distro had come back to Running and Docker Desktop repopulated its bind-mount cache. Postgres then did crash recovery before accepting queries. So: first check `wsl -l -v` shows `docker-desktop` Running, then try `docker start`; force-recreate only if the stale-mount error repeats. Insurance before any start that might trigger an upgrade: `appstoreenabled=false`.

**The asymmetry itself is unproven (2026-09-25, later the same day).**
Ruben asked "did you test docker stop and docker start?". That test cannot fail: `docker stop`/`start` leaves Docker Desktop's staging area intact, so it would have passed before the fix too. A real control on two disposable containers (one bind with a FILE destination, one with a DIRECTORY destination), sources removed: BOTH exited 127 with `no such file or directory`. So "a directory bind survives by coming up empty" is not supported either; the production error (`not a directory`) means the staged path existed as a directory, which could not be reproduced from WSL because Docker Desktop stages once at create and does not re-stage on start. runc reports only the FIRST failing mount, and the file mounts are listed first, so the outages do not show whether the 22 app directory mounts also failed. What stands: baking the opcache ini into the image removes that bind entirely. Unproven: the postgres single-directory initdb mount and the app directory mounts. The only decisive test is `wsl --shutdown` (or a Docker Desktop restart) followed by a start WITHOUT recreate; it kills every other session's containers, so it is Ruben's call.

**5th time, 19 Oct 2026, 11:38:** WSL restarted together with the Claude session. The openregister, dossiq and integriq custom_apps mounts came up empty, and Ruben saw "Page not found" on /apps/dossiq/ before any lane noticed. I had re-armed the session watchdog without its mount check (memory and disk only), so nothing fired. `docker restart nextcloud` fixed it at once, and occ status showed needsDbUpgrade false. **Every watchdog re-arm must keep the custom_apps mount check.** After a session restart, check `uptime -s` and the mount before resuming any measuring lane.
