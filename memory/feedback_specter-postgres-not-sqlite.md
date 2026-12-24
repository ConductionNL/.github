---
name: specter-postgres-not-sqlite
description: Always query the live Postgres intelligence DB (port 5433, container intelligence-db); the SQLite intelligence.db at the repo root is a stale fallback
originSessionId: 4e984ce7-ac52-4b3a-a866-4b4ba215bdb3
metadata:
  type: feedback
  node_type: memory
  hub: evergreen-refs
  visibility: public
---
The Specter intelligence database is **PostgreSQL** running in `docker-compose.intelligence.yml` (container `intelligence-db`, host port `5433`, **db `intelligence`** (NOT `intelligence-db` — that's the container name), user `specter`, password in the container's `POSTGRES_PASSWORD` env). Verified live 2026-06-25: 170 tables, ~2.29M rows total — `tenders`=81,950, `tender_documents`=30,296, `organizations`=16,891, `competitors`=1,349, `canonical_features`=37,172. Per-app scoring junctions exist (e.g. `tender_app_relevance`, `app_slug`-keyed; mydash = launchpad's catalog slug).

**Access trap (cost me an investigation):** the WSL host has **no `psql` client binary**, so `psql -h localhost -p 5433 ...` fails with command-not-found even though the port listens. Working paths: (1) `docker exec intelligence-db psql -U specter -d intelligence -tAc "..."` (canonical, no password needed); (2) for non-shell/TCP clients, a throwaway container: `docker run --rm -e PGPASSWORD="$PW" postgres:16-alpine psql -h host.docker.internal -p 5433 -U specter -d intelligence` where `PW` comes from `docker inspect intelligence-db ... POSTGRES_PASSWORD`. Also: `pg_stat_user_tables.n_live_tup` reads **0** for every table (never ANALYZEd) — that is stale stats, NOT empty data; use `count(*)` or `ANALYZE` for real counts.

The file `concurrentie-analyse/intelligence.db` (SQLite) at the repo root is stale — when I queried it for "Workspace 365" it returned 0 matches across all tables; in Postgres there were already 64 matching rows including the Workspace 365 main entry (id=1135) plus 54 reseller partners. Acting on the SQLite result almost led me to declare a competitor missing when in fact 35 source URLs were already seeded.

**Why:** Pipeline writes go to Postgres. SQLite is only retained as compat for old scripts and the offline pgdump backup (`intelligence.pgdump`).

**How to apply:**
- Before answering "is X in the intelligence database?", start the Postgres container if not running: `docker compose -f concurrentie-analyse/docker-compose.intelligence.yml up -d` (boots in ~1s).
- Query via `docker exec intelligence-db psql -U specter -d intelligence -c "..."` or via Python with `DB_PORT=5433 python3 ...` using `scripts/db.py`.
- Never trust the root-level `intelligence.db` SQLite for current state. If you find data there that isn't in Postgres, treat it as legacy.
