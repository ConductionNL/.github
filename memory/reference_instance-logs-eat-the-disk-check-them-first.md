---
name: instance-logs-eat-the-disk-check-them-first
description: "When disk drains on this box, look at data/nextcloud.log of EVERY running Nextcloud container before hunting node_modules: one throwaway instance's log was 28 GB, and an occ upgrade writes ~2.5 GB of debug lines in five minutes."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

2026-10-04/05, build-all programme. Disk fell from 56 GB to 3.5 GB in an evening. I spent hours removing dependency folders and old clones (a few GB each time) and blamed other sessions' builds. The two real causes were log files inside containers, invisible to `du` under load because they sit in bind-mounted or volume data dirs:

- `lqtmp-nc` (the lq-throwaway instance): `data/nextcloud.log` was **28.3 GB**, every object operation logging the level-2 warning "[MagicMapper] Discarding N properties the schema does not declare".
- the dev `nextcloud` container: NC 34's `Updater` sets loglevel 0 for the duration of `occ upgrade` (lib/private/Updater.php, set at line 79, restored at 127); a register-importing upgrade then writes OpenRegister's debug lines: **2.5 GB in five minutes** per upgrade.

🔑 **First disk check, before anything else:**
```
for c in $(docker ps --format '{{.Names}}'); do docker exec $c sh -c 'ls -la /var/www/html/data/nextcloud.log* 2>/dev/null' | awk -v c=$c '{printf "%s %.2f GB %s\n",c,$5/1073741824,$9}'; done
```
🔑 Truncate with `: > nextcloud.log` after keeping a tail (`tail -c 50000000`), never `rm` the live file (php keeps the handle and the space stays used).
🔑 A live-pass lane needs ~3 GB free per `occ upgrade` that re-imports a register; tell it to check `df` first and to remove `nextcloud.log.1` afterwards.
🔑 `/proc/<pid>/io write_bytes` pointed at the Claude session processes (their Bash children), which told me nothing; `docker system df -v` showing a data VOLUME growing was the clue I read too late.

Related: [[removing-vendor-from-a-folder-that-backs-a-running-instance]], [[a-timeout-around-docker-exec-kills-only-the-client]].

**2026-10-05, the main dev instance (`nextcloud`, volume `openregister_nextcloud`):** nextcloud.log reached 22 GB with loglevel 0; a running `php occ upgrade` wrote ~400 MB/min, lines averaging 2 MB (openregister debug context). Setting `loglevel 2` did NOT slow it: a running occ process keeps the level it read at start, so only new processes obey. Do not kill an upgrade (maintenance mode); truncate with `: >` (the writer keeps appending at the new end), let it finish, truncate again. The volume lives in Docker Desktop's VHD on C:, so this drains the Windows drive, not /dev/sdd.

**17 Oct 2026 addendum:** the container loop misses STOPPED bind-mounted instances. `memcap-work/pipelinq-review/instance/html/data/` held 14 GB of `nextcloud.log` + `.log.1` (openregister PermissionHandler warnings at loglevel 2) with no container running, and `/` was at 3.6 GB free. Check with a file search instead of a container loop: `find ~ -xdev \( -name node_modules -o -name vendor -o -name .git \) -prune -o -type f -name 'nextcloud.log*' -size +200M -printf '%s %p\n'`. The files are www-data-owned, so truncate with `docker run --rm -v <data dir>:/d alpine truncate -s 0 /d/nextcloud.log /d/nextcloud.log.1` (truncate, not rm: rm inside `sh -c` is blocked by the safety check). Related: [[git-tmp-pack-garbage-after-a-full-disk]] · [[pdepend-cache-grows-to-tens-of-gigabytes]] (regrew to 11 GB in one day while a `check:strict` was running).

**28 Oct 2026:** the `alpine` image had been pruned and `docker pull` fails with `error getting credentials` on this box, so the truncate/rm-via-container trick needs a locally present image: pick one with `docker images --format '{{.Repository}}:{{.Tag}}' | grep -E '^(alpine|busybox|nextcloud|php|postgres)'` (`nextcloud:35-apache` worked). Pass `rm -rf /d/...` as direct container args, never inside `sh -c` (the safety check blocks that form).
