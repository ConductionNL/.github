---
name: demo-stacks-run-fast-production-images
description: "Demo stacks (workspace-demo, any online demo) must run Nextcloud's fast production setup, not demo or dev images; same setup the checker benchmark measures"
metadata:
  node_type: memory
  type: feedback
  hub: hub_platform
  originSessionId: af57e5ac-870e-460f-a715-974138d78eb9
  modified: 2026-12-11T08:58:45.814Z
  visibility: public
---

Every online demo stack (ConductionNL/workspace-demo, which replaced kvk-demo on 10 Dec 2026, and any later one) runs on fast production images, never demo, dev or `:latest` images (Ruben, 11 Dec 2026).

**Why:** speed is now measured by the Common Ground Checker benchmark against Maykin's products (Open Klant, Open Zaak), and the demo is what people judge our speed on. The benchmark runs Nextcloud the way its admin manual recommends, so the demo has to match it. See [[commonground-checker-fork]].

**How to apply:**
- Use the official nextcloud image with APCu `memcache.local` (the image ships it), and Redis for `memcache.distributed` and `memcache.locking` via `REDIS_HOST`.
- Size opcache for all apps.
- Build apps with `npm run build` and `composer install --no-dev --optimize-autoloader --classmap-authoritative`.
- Run without debug, and run background jobs on system cron, never ajax.
- Pin every tag: the benchmark uses `redis:7.4.9-alpine`.
- On 11 Dec workspace-demo already did all of this. It also pinned redis, valkey and postgres in #280.
- The prebuilt demo images (`ghcr.io/conductionnl/workspace-demo-<demo>`, Ruben's choice of 27 Nov) are pinned per publish: image.yml writes the new tag into compose instead of a `latest` default (Ruben, 11 Dec, landing with feat/central-apps-image).
