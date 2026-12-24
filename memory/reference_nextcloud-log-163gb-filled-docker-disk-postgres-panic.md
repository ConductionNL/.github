---
name: nextcloud-log-163gb-filled-docker-disk-postgres-panic
description: "2026-07-24 outage: nextcloud.log grew to 163GB, filled the Docker disk to 0 bytes, and Postgres PANICked in an unrecoverable checkpoint loop — fix is truncating the log, not pruning volumes"
metadata:
  node_type: memory
  type: reference
  originSessionId: d6df20e9-3327-4925-a5a8-43ba620899f1
  modified: 2026-07-25T06:59:07.793Z
  hub: ops-incidents
  visibility: public
---

# 🔥🔥 `nextcloud.log` hit 163GB → Docker disk 100% → Postgres PANIC loop (2026-07-24)

**Symptom chain (looks like DB corruption, is actually disk):**
`occ` → `Doctrine\DBAL\Exception: the database system is in recovery mode`;
`status.php` → 500; every HTTP call dies. `docker logs conduction-postgres`:

```
PANIC:  could not write to file "pg_logical/replorigin_checkpoint.tmp": No space left on device
FATAL:  the database system is not yet accepting connections
DETAIL: Consistent recovery state has not been yet reached.
```

Postgres was in an **infinite loop**: replay WAL → end-of-recovery checkpoint →
PANIC (can't write) → restart → replay… It cannot self-heal; it needs free disk.

## 🔑 Diagnosis order (the host disk lies)
1. `df -h /` on the HOST looked FINE (27G free) — **do not stop here.**
2. The exhausted device is Docker's own data disk: `docker exec <c> df -h /` →
   `overlay 251G 239G 0 100% /`, and host `df | grep sdf` shows `/dev/sdf` at 100%.
3. `docker system df` → Images 27GB, Containers 8.9GB, **Local Volumes 200.3GB**.
4. `docker system df -v` → **`openregister_nextcloud` = 176.7GB** (the LIVE volume).
5. Inside it: `du -sh /var/www/html/data/*` → **`nextcloud.log` = 163GB**. One file.

## ✅ The fix (safe, instant, 163GB back)
```bash
docker exec nextcloud bash -c 'cp /dev/null /var/www/html/data/nextcloud.log'
```
100% → 32% used. Postgres then logged `checkpoint complete` →
`database system is ready to accept connections` within seconds. No data loss;
the app-config markers and register ids all survived intact.

⚠️ **Do NOT reach for `docker volume prune` / `docker image prune -a` first.** They
were the only other "reclaimable" space (17.8GB / 9GB) but on this shared box they
would destroy other agents' volumes and locally-built images — and they were never
needed. `docker builder prune` freed 0B. Dangling images: 0. The whole outage was
ONE log file. Cf. [[no-bulk-docker-container-ops]].

## Why the log exploded — RE-DIAGNOSED 07-25 (three stacked faults, correcting an earlier wrong note)
An earlier version of this note blamed "full register/schema JSON dumps" — that was
a mis-sample. A proper by-bytes profile (`tail | python3` counting bytes per app +
per message) found:
1. 🔥 **76.7% of all bytes = ONE deprecation, logged with a full 15-frame stack
   trace (~136 KB each)**: `Calling OCP\DB\QueryBuilder\IQueryBuilder::orX without
   parameters is deprecated`. Fired from `openregister/lib/Db/MultiTenancyTrait.php`
   `applyActiveOrgFilter` on the **notifications polling endpoint** every browser
   tab hits every few seconds. **ALREADY FIXED in code** — commit `6dacfe1bc`
   ("guard empty orX()… fixes #2084"), present at the served HEAD (spread form
   `orX(...$orgPredicates)` + fail-closed empty guard). The firehose was the running
   process serving **STALE OPCACHE bytecode** from before the fix → resolved by an
   opcache reset (`apachectl -k graceful`). So: NOT an open code bug. (There are ~24
   other empty `expr()->orX()/andX()` sites in openregister facet/audit handlers —
   only fire on search/facet paths, far lower volume; worth a sweep but not the cause.)
2. **`loglevel = 0` (DEBUG)** captured it at all — 4586/5000 sampled entries were
   DEBUG, only 3 WARN + 1 ERROR. Fix: `occ config:system:set loglevel --value=2`
   (revert: `config:system:delete loglevel`). Instantly cut refill to ~zero.
3. 🔥🔥 **`log_rotate_size` WAS set (100 MB) but never enforced — because
   `OC\Log\Rotate` `last_run = 0` (never ran).** Root cause: **background jobs are
   DEAD instance-wide** — no cron container, `lastcron` stuck at 2026-07-17,
   **954 / 1091 jobs never run**. So retention eval, directory sync, previews,
   cleanup are all silently dead too. ⚠️ Reviving is HIGH blast radius on the shared
   box (954 dormant jobs fire at once) — a user decision, not a unilateral one.

## Prevention
- **loglevel 2, not 0**, on the shared instance (done 07-25).
- The `log_rotate_size` guard only works if background jobs actually run — the real
  fix is cron/`background-job:worker`, not just the config key.
- Before any long `occ maintenance:repair` on 8080, check
  `docker exec nextcloud df -h /` — a repair on a near-full docker disk is how this
  surfaced (it was the write that finally hit 0).

See [[woo-orphaned-capability-and-resolve-sentinel-drift]] for the session
this surfaced in, and [[dev-container-topology]] for the container map.
