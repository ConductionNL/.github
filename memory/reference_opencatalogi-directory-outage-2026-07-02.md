---
name: opencatalogi-directory-outage-2026-07-02
description: directory.opencatalogi.nl federation host is broken (old OR → 500 AppHost class-not-found) AND its directory is empty
metadata:
  node_type: memory
  type: reference
  originSessionId: 91b02e74-2f1f-423b-8278-9c1fa359fa06
  hub: ops-incidents
  visibility: public
---

The canonical central federation directory `directory.opencatalogi.nl` (hardcoded default `DEFAULT_DIRECTORY_URL` in opencatalogi `lib/AppInfo/Application.php`; the public listing endpoint is `/index.php/apps/opencatalogi/api/directory`, GET, returns `{"results":[...],"total":N}`) was found broken on 2026-07-02:

- Instance is **NC 30.0.4** (well behind NC34 fleet). At times `status.php` showed `maintenance:true, needsDbUpgrade:true` → every endpoint 503.
- When up, `/apps/opencatalogi/` throws **500**: `Class "OCA\OpenRegister\AppHost\Controller\GenericDashboardController" not found` (opencatalogi Application.php ~line 219). Root cause: the OpenRegister installed there is TOO OLD — it lacks the `AppHost\Controller\GenericDashboardController` that current OpenCatalogi aliases into its own namespace. Fix = upgrade OpenRegister (and complete `occ upgrade` + `occ maintenance:mode --off`) on that server.
- Even when the public `/api/directory` returned 200, it was **empty** (`total:0` at limit=100) — zero registered listings. So a fresh instance syncing the directory finds NOTHING to federate.

Impact: the OpenCatalogi federation demo ("find federated catalogi via directory.opencatalogi.nl + search them") cannot work until that server is upgraded AND the directory is re-populated with instance listings. This is Conduction's own infra — needs ops, not a client-side/app fix.

Related: [[apphost-nav-route-infoxsd]] · [[opencatalogi-clean-install-wizard-blocker]] · [[nc34-fleet-compat-sweep-2026-06-16]]
