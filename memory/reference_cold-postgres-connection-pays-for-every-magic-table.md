---
name: cold-postgres-connection-pays-for-every-magic-table
description: "Each new Postgres connection pays 0.5-4 s the first time an OR query touches many magic tables (a UNION's planning, createSchema()); per-request PHP connections make every request cold; dbpersistent=true plus scoping the scan fixes it."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

Measured 2026-11-23 on the :8076 livepass stack (334 magic tables, 187 in the dossiq register), lane demo-perf, for the demo film.

- A request that UNIONs over many magic tables is slow ONLY on a fresh connection: Postgres loads the catalogue and relcache for every arm. `GET /api/objects/dossiq/case?_extend[]=status` spent 650 ms in **bind** (where an unnamed statement is planned) for a 187-arm UNION; execute took 3 ms. The same call repeated in one PHP process took 38 ms. Look at `bind` durations in the log, not `execute`.
- PHP opens a new connection per request, so every request is cold. `occ config:system:set dbpersistent --value=true --type=boolean` took that extend call from 1038 to 263 ms, `cloud/user` 117 to 61 ms, launchpad manifest 167 to 90 ms. Keep Apache `MaxRequestWorkers` below Postgres `max_connections` (80 under 100 there). Each worker warms separately, so warm up with parallel requests (`~/sig-lanes/demo-movie/perf/warm.sh`).
- Code fixes, both opened and not merged (the integrator lands openregister PRs): or#11003 (an `_extend` preload reads only the tables of the schemas its properties `$ref`: 187 arms to 1) and or#11004 (`HierarchyDescender` read columns with `createSchema()`, introspecting all 334 tables, 3.9 s per cold request, so a case's `/grants` took 4.5 s; now one `information_schema` query, 0.3 s).
- Still open: the deprecated `GET /api/objects/{id}/available-actions` has no register or schema, so it UNION-scans every table (3 s cold); nextcloud-vue `useLifecycleTransitions` should move to `/api/objects/{register}/{schema}/{id}/actions`.

**How to diagnose:** build excimer in a throwaway container (`docker run --rm -v $PWD:/out nextcloud:34-apache bash -c 'apt-get install -y $PHPIZE_DEPS; pecl install excimer; cp $(php-config --extension-dir)/excimer.so /out/'`), `docker cp` it in, and profile the FIRST call of the controller in a CLI script with `php -d extension=/tmp/excimer.so` (the repeat call hides the cost). Postgres: `ALTER SYSTEM SET log_min_duration_statement=0` + `pg_reload_conf()` for one request, then reset; keep the window short, because a cron run in it pollutes the counts.

Related: [[or-tableexists-and-bare-uuid-n1]] · [[or-magic-table-scan-n1]]

27 Oct 2026 profiling on :8080 (1,748 magic tables, 1,731 with a live register/schema, host load average 30 to 54 on 14 cores from ~36 chrome and ~57 php processes): a plain object GET costs ~2 to 3.7 s purely from host load (an empty authenticated OCS request costs the same; `status.php` 0.6 to 1 s against ~20 ms idle), so slow GETs in lane probes are mostly the box, not OpenRegister. The extra ~3.5 s of `_extend=caseType|status|assignee` comes from `CacheHandler::preloadObjects()` -> `MagicMapper::findMultiple()` running one UNION ALL over ALL magic tables (1.5 to 3.6 s in psql, vs 140 to 470 ms over register 23's 187 tables); fixed by looking in the object's own register first (openregister #4962). `MagicMapper::loadTableColumnCache()` and `MagicFacetHandler` filtered `information_schema.columns` with `LOWER(table_name) = ?`, which defeats the catalog index (18 to 33 ms vs 3 to 4 ms per table per request); fixed by comparing the stored lower-case name (#4963). Probe timing: wait out the load before reading a lazily rendered element (an eyebrow that "never rendered" appeared ~5 s late).
