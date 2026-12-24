---
name: lasuite-local-run-and-spectr-preservation
description: "La Suite Docs RUNNING locally (13 containers, project 'docs', localhost:3000, login impress/impress, violet theme live). Working recipe: 2 port remaps + docker credsStore bypass. Disk 95% is HOST fs; Docker VM has 84GB free. spectr = 3 stores, 2 orphaned volumes backed up."
metadata:
  node_type: memory
  type: reference
  originSessionId: 8567f7d8-76cd-42e0-8782-0a40ca167d08
  modified: 2026-07-26T22:54:44.411Z
  hub: dev-environment
  visibility: public
---

## ✅ 2026-07-27 — La Suite Docs is RUNNING locally. Working recipe:
1. **Two port remaps** in `/home/rubenlinde/lasuite-docs/compose.yml` (convenience exposures only — services talk internally over the docker net): `keycloak` `8080:8080`→**`8085:8080`** (8080=NC dev), `kc_postgresql` `5433:5432`→**`5434:5432`** (5433 taken). OIDC flow uses **nginx:8083**, NOT keycloak's host port, so remapping keycloak is harmless.
2. **🔴 docker credsStore is BROKEN** — `~/.docker/config.json` has `"credsStore":"desktop.exe"`; the Windows helper fails over the WSL vsock (`accept4 failed 110`) so EVERY `docker pull`/build dies with `error getting credentials`. Bypass WITHOUT touching global config: `DOCKER_CONFIG=<tmpdir with empty {} config.json>` (images are public → anonymous works). Prefix docker/make with it.
3. Run: `DOCKER_CONFIG=… make -C /home/rubenlinde/lasuite-docs bootstrap FLUSH_ARGS='--no-input'` (idempotent: net create `||true`; builds backend/frontend/y-provider, migrate, `demo` seed, then `make run`). ⚠️ frontend `yarn install` hit a TRANSIENT `EAI_AGAIN registry.yarnpkg.com` DNS blip (WSL flakiness) → re-ran, backend cached, succeeded.
4. Verified: 13 `docs-*` containers up; **localhost:3000** HTTP200 (Next compiles ~30s first hit); API 8071; Keycloak OIDC via 8083; **login impress/impress** full round-trip works; **violet theme renders live** (New button + logo = La Suite brand violet). Demo seed = ~46 gibberish docs. Live reference for [[lasuite-parity-and-govt-theming]] cross-checks.
- 🔑 **Disk: the 95% is the HOST WSL fs (`/dev/sdd`); Docker Desktop's VM disk has ~84GB free** (`docker run --rm alpine df -h /` shows the VM, not the host). La Suite images/volumes go to the VM → NO cleanup was needed; nothing deleted.

## ✅ 2026-07-27 — La Suite **Messages** also running locally (2nd product)
- Repo `suitenumerique/messages` (MIT, very active) → cloned `~/lasuite-messages`; `DOCKER_CONFIG=<bypass> make bootstrap` (needs the same credsStore bypass). 6 containers (`st-messages-*`: frontend, backend-dev-light, worker, keycloak, postgres, redis), ~26 min.
- 🔑 **ZERO port collisions by design** — everything namespaced into **8900–8920 + 9120** (frontend **8900**, backend 8901, keycloak 8902, pg 8912, redis 8913). Own compose project name `st-messages`, so it cannot clash with the `docs` project. No remapping needed.
- Login: ProConnect button → Keycloak realm `messages` → **user1@example.local / user1**. Inbox renders (Inbox/Drafts/Sent/Archives/Spam/Trash); empty until `make bootstrap-full` (adds OpenSearch, Postfix MTAs, rspamd, object storage).
- 🔥 **Cross-product token validation**: Messages resolves the SAME deployed Cunningham violet as Docs — brand-550 `#5E5CD0`, brand-600 `#534FC2`, brand-650 `#4844AD`, gray-850 `#25252F`, gray-100 `#E2E2EA`; its primary button = brand-550 fill / brand-050 `#eef1fa` text / **font-weight 500** / radius 4px. That independently confirms every nldesign fix in [[lasuite-parity-and-govt-theming]] (weight 700→500, text gray-900→850, hairline gray-200→100).
- Other products (researched, NOT run): **Drive** = 9 port collisions + mandatory Collabora AND OnlyOffice (~10-14GB); **Meet** = 10 collisions + summary/agent containers pointed at `configure-your-url.com` placeholders; **Calc** = ABANDONED (2025-06) and its compose declares `name: docs` → would HIJACK the running Docs project — never run from a fresh checkout; **Grist** = no repo in suitenumerique/numerique-gouv but IS La Suite, lives in the separate **`gristgouv`** org (+ compose example in `numerique-gouv/helm-charts/charts/grist/`); **Tchap** = separate org `tchapgouv`, needs a full Matrix/Synapse stack (`tchap-docker-integration`), not part of suitenumerique.
- 🔑 `lasuite-network` is a real cross-app convention (13 repos declare it, `docker network create lasuite-network || true` in each Makefile) but there is **NO official meta-compose** — each app bootstraps independently and they find each other on that bridge.

🔥 **Cleanup plan (2026-07-26). User: preserve ALL spectr data. Backups DONE (below); no volumes deleted (unnecessary).**

## Host state (2026-07-26)
- Disk `/dev/sdd` **95% (226/251G, 13G free)** — cleanup is a prerequisite to running La Suite. RAM 21Gi, ~11Gi free (enough).
- Docker: 14 containers (13 running), 62 images, **107 volumes**. Reclaimable ≈ **55GB**: images 9GB, build cache 2.5GB, **local volumes 43GB (97 of 107 orphaned)** — the volume chunk is the risky one.

## 🔴 "the spectr database" = THREE stores at different risk (user: keep all three)
- `concurrentie-analyse_intelligence-pgdata` → on **running** `intelligence-db` (postgres:16-alpine) → prune-SAFE (attached).
- **`spectr-spike_spectr_spike_db` + `spectr-spike_spectr_spike_nc` → ORPHANED/dangling → a blanket `docker volume prune` DELETES them.** This is exactly what "keep the spectr DB" guards against. Also `spectr-sync-runner` (python:3.11-slim) container is running.
- NC `spectr` **register 2444** lives in `conduction-postgres` (pgvector pg16, the main NC DB) — kept anyway. 🔑 per a private note "spectr DB" has meant register 2444 in some waves vs the intelligence-db in others — CONFIRM per wave.
- Safe cleanup rule: back up first (pg_dump intelligence-db + tar the 2 spectr-spike volumes), then remove orphaned volumes BY NAME excluding the spectr ones — NEVER blanket `docker volume prune` (see [[no-bulk-docker-container-ops]]).

## La Suite Docs (suitenumerique/docs, backend codename "impress") local topology
- Clone at `/home/rubenlinde/lasuite-docs`. 100% Docker-Compose + Makefile; no host-native path. `compose.yml` + `compose-e2e.yml`.
- `make bootstrap FLUSH_ARGS='--no-input'` (creates `lasuite-network` external net, builds 3 images backend/frontend/y-provider via uv+yarn, migrates, `demo` seeds superuser admin@example.com/admin) → `make run` (~14 containers) → `https://localhost:3000`.
- **Auth: Keycloak MANDATORY** (no dev-login bypass) but pre-seeded — login **`impress`/`impress`** (realm auto-imports from `docker/auth/realm.json`). Drags in a 2nd Postgres (`kc_postgresql` pg14.3) just for Keycloak.
- Services: postgresql(pg16, host 15432), redis(5), mailcatcher(1081), minio(9000/9001), app-dev Django(8071), celery, nginx(8083), **keycloak(8080)** + kc_postgresql(5433), y-provider(4444)+converter, docspec(4000), frontend Next.js(3000). ~6-10GB disk, ~4-6GB RAM.
- 🔴 **#1 blocker: Keycloak wants host 8080 = the NC dev instance (admin:admin).** Remap Keycloak (compose `keycloak.ports` + `KC_HOSTNAME`/`OIDC_OP_*` in `env.d/development/common` + realm redirect hosts) so NC stays up, OR stop NC. Port 3000 also clashes with OR local-env UI if that's running.
- Theme renders **VIOLET by default** locally (cunningham.ts `whiteLabelGlobals` from `@gouvfr-lasuite/ui-kit`; violet already baked into committed `cunningham-tokens.ts` `brand-650 #4844AD`). Useful for live cross-checks of [[lasuite-parity-and-govt-theming]]. ⚠️ depends on `@gouvfr-lasuite/ui-kit` npm scope resolving (same class of risk as the broken `@gouvfr/dsfr` install).
