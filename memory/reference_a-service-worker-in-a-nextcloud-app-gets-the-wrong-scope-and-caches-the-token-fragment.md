---
name: a-service-worker-in-a-nextcloud-app-gets-the-wrong-scope-and-caches-the-token-fragment
description: "In a Nextcloud app, Service-Worker-Allowed built from linkTo() names the /custom_apps/ file path so the worker never registers, and a worker that keys its cache on a navigation's request.url stores the #token= fragment (a full JWT) in Cache Storage"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  visibility: public
---

portaliq's installable `/site` (2026-10-02 to 10-04), two defects in one worker:

- **Scope.** The header `Service-Worker-Allowed` was set from `linkTo('portaliq','')`, which is the app's FILE path. On an instance with apps in `custom_apps`, both `/apps/portaliq/portal/sw.js` and `/index.php/...` answered `Service-Worker-Allowed: /custom_apps/portaliq/`, so registration with the route scope failed. Fix (portaliq#1114): derive the allowed scope from the address the worker was requested on, minus `portal/sw.js`. Test with pretty URLs, `index.php`, a webroot and a query string.
- **Token in the cache.** A navigation's `request.url` keeps its fragment. After DigiD sign-in the worker cached `.../site?portal=wilgenboom#token=eyJ...`, so the session JWT sat in Cache Storage (and lookups missed, since the next load has no fragment). It also answered cached pages cache-first while online, and a refused fetch inside `respondWith` surfaces as `ERR_FAILED`. Fix (portaliq#1144, cache `portaliq-shell-v5`): drop the fragment from keys, never `respondWith` an online navigation, serve the shell only when `navigator.onLine === false`, cache only `ok`, `type==='basic'`, non-redirected responses, and rename the cache so activate deletes old keys.

Also: the worker's never-cache rule had to widen from `/portal/api/` to `/api/`, or `/api/content/site` would be cached because it ends in `/site` like the shell page.

**How to apply:** any fleet app shipping a service worker: compute scope from the request URL, not `linkTo`, and inspect Cache Storage after a sign-in.

Related: [[site-parity-programme]]
