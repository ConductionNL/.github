---
name: nextcloud-log-flood-disk-full
description: "nextcloud.log grew to 109GB and filled the 251GB docker disk — caused container crash, lost bind mounts, maintenance flapping; loglevel+log_rotate_size now capped"
metadata:
  node_type: memory
  type: reference
  originSessionId: 9444d085-7f1a-4298-8cc1-89403557cc32
  hub: dev-environment
  visibility: public
---

2026-06-12: `/var/www/html/data/nextcloud.log` had grown to **109 GB** (debug-level logging — OR logs debug in every constructor — under weeks of test traffic), filling the docker-desktop VM disk (251 GB) to 100%. Symptoms before diagnosis: container crash/restart **without bind mounts re-attaching** (all custom_apps dirs became empty root-owned stubs → apps vanished from `occ app:list` while oc_appconfig rows stayed intact), maintenance-mode flapping, 500/503s, `fwrite(): Write of N bytes failed with errno=28`.

**Fix applied:** `truncate -s 0` the log, then `occ config:system:set loglevel --value=2 --type=integer` and `occ config:system:set log_rotate_size --value=104857600 --type=integer` (100 MB rotation).

**How to recognize again:** apps disappear from app:list but DB registrations intact → check `ls -la /var/www/html/custom_apps/` for empty 40-byte root-owned mount stubs → `docker restart nextcloud` re-attaches. Check `df -h` inside the container FIRST when NC behaves erratically.

**Recurrence 2026-06-12 (same day, new cause):** log regrew to 33 GB despite loglevel=2 + 10MB rotate — every occ call and request logged a full exception trace because the DEPLOYED openbuild (openregister/custom_apps/openbuild) registered `OCA\OpenBuild\Command\SeedHelloWorldFixture` in info.xml but had NO lib/Command/ dir (deploy drift; the host repo apps-extra/openbuild has the class). Fixed by truncating + copying lib/Command/ into the deployed copy. Lesson: a single repeated registration-error trace defeats rotation; on log regrowth, `tail` the log and fix the flooding app, don't just truncate.

Related: [[dev-container-topology]]
