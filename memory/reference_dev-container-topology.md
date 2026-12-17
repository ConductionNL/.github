---
name: dev-container-topology
description: "The running nextcloud dev container belongs to compose project `openregister`, not the .github compose file; how to find the real config and DB"
metadata:
  node_type: memory
  type: reference
  originSessionId: 958c898b-a2e5-4569-9bce-a8c9971dd797
  hub: evergreen-refs
  visibility: public
---

The running `nextcloud` dev container is compose project **`openregister`**. **As of 2026-07-03 its config file is `apps-extra/.github/docker-compose.yml`** (per-app bind mounts ~line 117-132, format `- ../<app>:/var/www/html/custom_apps/<app>`) — this CHANGED from the older `openregister/docker-compose.yml`; ALWAYS re-verify: `docker inspect nextcloud --format '{{index .Config.Labels "com.docker.compose.project.config_files"}}'`. Editing that compose + `docker compose -p openregister -f <it> up -d nextcloud` DID take effect (added the hermiq mount).

Live mounts can DIVERGE from the compose file (e.g. `doriath` mounted manually, absent from compose). Check `docker inspect nextcloud --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{println}}{{end}}'` before any recreate.

DB: **container renamed `openregister-postgres` → `conduction-postgres`** (container_name in the current compose; aliases `db` + `conduction-postgres`; POSTGRES_USER=nextcloud). Data volume **`openregister_db`** is preserved across the rename (oc_admin user + all data intact). NC DB=`nextcloud`, prefix `oc_`, app user `oc_admin` (pw in config.php). Query: `docker exec conduction-postgres psql -U oc_admin -d nextcloud -tAc "..."`.

**RECREATE GOTCHA (cost an env outage 2026-07-03):** `docker compose up -d nextcloud` recreates the postgres dependency too, under the compose's CURRENT `container_name` (`conduction-postgres`). If config.php's `dbhost` still names the OLD container (`openregister-postgres`), NC 500s instance-wide with `SQLSTATE[08006] could not translate host name "openregister-postgres"`. Fix: `docker exec nextcloud sed -i "s/'openregister-postgres'/'conduction-postgres'/" /var/www/html/config/config.php` (single dbhost line; back it up first), then `occ status` should return `installed: true`. [[openregister-disable-cascade-500]] [[wsl-docker-bindmount-postgres-crash]]

config.php returns void (sets `$CONFIG`, doesn't `return` it) — `require`/`include` yields int 1. Read values by grepping the literal `=> ` lines, not by executing the file. See [[app-served-paths]].

## ⚠️🔥🔥 `gh` is SNAP-CONFINED and cannot read `/tmp` — `--body-file` fails SILENTLY

`gh pr create --body-file /tmp/…` fails with *"no such file or directory"* **while the branch
still pushes fine**, so a bump wave can push 21 branches and create **zero PRs** with no obvious
error. Put body files under `$HOME`, never the scratchpad, when `gh` will read them.
🔑 Symptom: branches exist on origin, `gh pr list` is empty, and nothing looks broken.

## ⚠️🔥🔥 My hardcoded fleet repo list has been WRONG repeatedly — ENUMERATE, don't recite

Missed **`hermiq`** entirely for most of a session (confusing it with `hrmq` — two separate live
repos), then missed **`portaliq`** from a bump list. Both found only by **enumerating all ~287
active org repos**. ⚠️ **GitHub code search returned EMPTY for a string that demonstrably exists**
— it is unreliable for fleet sweeps; enumerate repos and read files instead.
🔑 Also verify the *premise* per repo: `hermiq` was on `2.1.0-vue3.17`, not the `3.0.0-vue3.4`
the list assumed, so bumping it would have crossed a **breaking 3.0.0 major**
(`refactor(flow)!: retire the action-list flow editors`).

`gh repo list ConductionNL --limit 400` is NOT a full enumeration: on 2026-10-09 the org had 418 repos, the list stopped at exactly 400 and silently dropped the rest, so a branch survey built on it under-counted. Use a limit well above the real org repo count and treat a result that equals the limit as truncated.
