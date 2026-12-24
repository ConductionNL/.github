---
name: slow-instance-was-opcache-not-the-database
description: "The dev instance 'felt down' with a 12GB DB — the cause was opcache.max_accelerated_files=10000 against 278,251 PHP files; the identical query was 50,000x faster in raw SQL"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-14T18:08:52.114Z
  hub: dev-environment
  visibility: public
---

2026-08-14. The shared dev instance became unusable after a day of sync
benchmarking. Database was 12 GB with 3,101 magic tables, so the DB was the
obvious suspect. **It was not involved at all.**

    status.php (core, no app stack)          0.094 s
    OR registers?_limit=1                    3.00  s
    OR flow-runs?_limit=1                    6.31  s
    the SAME flow-runs query in raw SQL      0.000127 s   ← 50,000x

Against a **1,261-row** table. `opcache.max_accelerated_files` was **10,000**
while the container held **278,251 PHP files** across 44 custom apps: opcache
filled, evicted continuously, and every request recompiled whatever had been
thrown out since the last one.

Raised to `max_accelerated_files=65407` (prime — opcache rounds up to one
internally), `memory_consumption=512`, `interned_strings_buffer=64`:

    NC capabilities  2.78 s -> 1.26 s      OR registers  3.00 s -> 1.43 s
    OR flow-runs     6.31 s -> 2.13 s

🔑🔥 **A slow instance is NOT evidence about the database. Time the raw query
first** — a large gap between SQL and HTTP says the answer is somewhere else
entirely. I spent an hour on table counts and row sizes before checking.

⚠️ The ini lives at `apps-extra/.github/docker/php/zz-conduction-opcache.ini` on
the HOST and is bind-mounted read-only into the container — `docker exec` cannot
edit it. Find the host source via `docker inspect --format '{{range .Mounts}}'`.
Needs `docker restart`, not `apachectl -k graceful`.

⚠️ It already carries a measured decision: **JIT is disabled deliberately**
(1255 cost ~140 ms/request under mod_php prefork with an 8M buffer). Do not
re-enable without raising `jit_buffer_size` and re-measuring.

⚠️ CLI opcache is OFF (`enable_cli=Off`), so `docker exec php -i` tells you
nothing about the web path's cache state. The INI values are shared; the enabled
flag is not.

Related: [[large-db-slows-writes-and-audit-is-the-bulk]]
