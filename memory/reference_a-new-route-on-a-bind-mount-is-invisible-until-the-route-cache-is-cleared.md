---
name: a-new-route-on-a-bind-mount-is-invisible-until-the-route-cache-is-cleared
description: Nextcloud's CachingRouter keeps an app's route table in the local cache (APCu); a route added to appinfo/routes.php on a bind-mounted app 404s until the container restarts or the app version changes.
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

Measured 2026-10-07 on the tables-dev instance (:8097, NC 34). I added `view#widgetTypes` to
`appinfo/routes.php`, the file was visible inside the container, PHP had been reloaded with
`kill -USR2 1`, and the endpoint still returned 404. A route dump from `OC\Route\Router` inside the
container listed every other tables route and not this one.

`lib/private/Route/CachingRouter.php` stores the loaded route collection in
`$cacheFactory->createLocal('route')`, which is APCu in the docker image. A graceful Apache
restart keeps APCu; `docker restart <container>` clears it, and so does an app version bump
(the cache key carries the version), which is why routes added before an `occ upgrade` never
showed the problem.

🔑 After editing `appinfo/routes.php` on a bind-mounted app: `docker restart <container>` (or
`occ maintenance:repair`-free alternative: bump nothing, just restart). The 404 reads exactly like
a typo in the route name; a `grep` of the file proves nothing. Related: PHP opcache holds bytecode
for 60 s ([[dev-environment]]) and the JS bundle is cached by app version
([[a-live-control-can-pass-on-a-cached-bundle]]); this is the third cache layer.

**Again on 18 Oct 2026 (screens round 14):** DqCatalogus measured an empty card (+0.12, "worse") and DqBesluit was suspected of the same, because a new dossiq route answered 404 on :8080. Two lanes guessed wrong first: an access problem ("pieter isn't admin", which was false), then a library bug. One `docker exec nextcloud apache2ctl graceful` between shots fixed it, and the number became real. **Measuring lanes: before shooting a branch that adds a route, curl that route as the test user. A 404 for a route that exists in routes.php means the cache, not the code.**
