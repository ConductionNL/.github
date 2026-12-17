---
name: nc-duplicate-route-name-collision-needs-postfix
description: "Two NC routes with the same controller#method generate the same internal route name — the later silently displaces the earlier; fix with 'postfix'"
metadata:
  node_type: memory
  type: reference
  originSessionId: ab58fbf8-f5c5-4558-b5a1-288fb89e3b64
  modified: 2026-07-24T11:13:49.924Z
  hub: hub_platform
  visibility: public
---

🔥 In `appinfo/routes.php`, the route **name is derived from `controller#method`** — so two
entries targeting the same method collide, and **the later one silently wins**. No error, no log.

Found live 2026-07-24 in softwarecatalog: `GET /apps/softwarecatalog/` returned **404 for every
user** (the Nextcloud app-switcher entry point was dead) while every sub-path worked.

```php
['name' => 'dashboard#page', 'url' => '/',       'verb' => 'GET'],                      // line 21
['name' => 'dashboard#page', 'url' => '/{path}', 'verb' => 'GET',                       // line 276
    'requirements' => ['path' => '.+'], 'defaults' => ['path' => '']],                  // ← displaces the first
```
The SPA catch-all displaced the bare-root route, and its own `'.+'` requirement **can never match
an empty path** → the app root 404s.

**Fix — add `postfix` to disambiguate the generated name (keeps both routes):**
```php
['name' => 'dashboard#page', 'url' => '/{path}', 'verb' => 'GET',
    'requirements' => ['path' => '.+'], 'defaults' => ['path' => ''], 'postfix' => 'spa'],
```
Verified live: root 200, sub-paths 200 (sc#392).

## Detect
```bash
grep -oP "'name' => '\K[^']+" appinfo/routes.php | sort | uniq -d
```
Any duplicate = one of those routes is dead. ⚠️ A `'{path}'` catch-all with `requirements '.+'`
**never** serves the bare root even alone — pair it with a separate `'/'` route (postfixed).

🔑 Curl the app's **own entry URL** after touching routes; a 404 there is invisible to unit tests
and to any test that navigates by sub-path. Related: [[app-served-paths]],
[[hydra-gate-route-reachability]] (which checks method existence, NOT name collisions).
