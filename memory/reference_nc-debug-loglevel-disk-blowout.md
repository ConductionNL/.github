---
name: nc-debug-loglevel-disk-blowout
description: "DEBUG loglevel on the dev instance grew nextcloud.log to 165GB and filled the disk, taking the whole instance down"
metadata:
  node_type: memory
  type: reference
  originSessionId: bfd70571-4335-47cf-a887-5165737ba5e0
  hub: dev-environment
  visibility: public
---

On 2026-07-09 the shared dev instance (`:8080`, container `nextcloud`, volume `openregister_nextcloud`) hit **100% disk** (overlay `/dev/sde` 251G, 0 avail). Cause: **`nextcloud.log` = 165GB + `nextcloud.log.1` = 14GB** (179GB of log). Actual user data was ~1GB. Postgres then failed every write with `SQLSTATE[53100] could not extend file … No space left on device` — so it presents as broken OpenRegister/import/connector calls, NOT as an obvious disk error.

**Root cause:** `loglevel` was DEBUG (0). OpenRegister emits heavy per-request DEBUG spam — `[DeepLinkRegistry] Registered deep link for <app>::<schema>` re-runs for EVERY fleet app on EVERY request, plus `[OrganisationMapper]` and QueryBuilder deprecation lines. Across the whole fleet + days of uptime → 165GB.

**Fix (safe, ~seconds):**
- `docker exec nextcloud sh -c 'truncate -s 0 /var/www/html/data/nextcloud.log /var/www/html/data/nextcloud.log.1'` (truncate keeps the inode for the running process; the log is transient diagnostic output, not data). Freed 99%→24% (183G).
- `docker exec -u www-data nextcloud php occ log:manage --level warning` to stop it re-filling (regrows to 100s of KB within seconds at DEBUG). Reversible: `--level debug`.

**Diagnostic before truncating:** `tail -c 400000` the log (never `cat`/`grep` the whole 165GB file) and `grep -oE '"message":"[^"]{0,90}' | sort | uniq -c | sort -rn` to identify the spam source.

Watch item: the `openregister` DeepLinkRegistry per-request re-registration is the dominant DEBUG emitter fleet-wide — a candidate to gate behind a "registered once" guard if DEBUG must stay on. See [[dev-container-topology]], [[spectr-data-ingestion-and-cron-gap]].
