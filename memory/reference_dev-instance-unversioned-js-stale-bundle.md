---
name: dev-instance-unversioned-js-stale-bundle
description: "The shared nextcloud dev instance serves app JS with no ?v= param + 6-month max-age, so browsers run STALE bundles until a hard refresh — info.xml bumps don't help"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6b2f7b38-1419-4a99-93f6-6482a110b578
  hub: dev-environment
  visibility: public
---

On the shared `nextcloud` dev instance (localhost:8080), **script tags carry no `?v=` cache-bust param** and are served with `Cache-Control: max-age=15778463` (≈6 months). Verified 2026-07-08: **0 of 23 scripts** on a larpingapp page had `?v=` — including core (`/dist/core-main.js`) and every custom app (`/custom_apps/<app>/js/...`). So it is **instance-wide**, not app-specific.

**Consequence:** after you rebuild an app's JS (bind-mounted `custom_apps`), the browser keeps running the **first bundle it cached this session** — a normal reload does NOT refetch (max-age not expired, same URL). This silently wastes hours: you rebuild, redeploy, reload, and see no change; features that were in the *first* cached build work, later fixes don't.

**`[[reference_nc-immutable-cache-bust]]` (bump info.xml) does NOT help here** — that busts the `?v=` query, but there is no `?v=` on these URLs.

**To actually load a rebuild:**
- Playwright/browser MCP: `browser_close` then re-navigate → spins up a **fresh browser context with an empty HTTP cache** (you'll have to log in again — that's the tell it worked). This is the reliable way to verify a rebuild.
- A `fetch(url, { cache: 'no-store' })` returns the fresh file (good for confirming the *disk* build is correct), but does NOT change the already-loaded ES module.
- Real users: hard refresh (Ctrl+Shift+R).

**Diagnostic:** read the `<script src>` — if it lacks `?v=`, you're in this trap. `document.querySelectorAll('script[src]')` + check `?v=`. Confirm the disk build is correct with a `no-store` fetch grep before blaming code.

Root cause is the instance's asset-serving config (custom_apps served directly with long cache, no version query), not the app. Related: [[ncvue-app-lib-resolution-and-beta-publish]]. Larpingapp icon fix (registerIcons) looked broken for a long time purely because of this stale-bundle trap — the fix was correct on disk the whole time.

## `occ maintenance:repair` clears it server-side (2026-09-01)

Measured again with a `?v=d6ca5530-0` PRESENT on every script and **unchanged across five rebuilds**. The page went fully blank with
`TypeError: Cannot set properties of undefined (setting 'render')` — which reads exactly like a circular import, not a cache.

It cost four rebuild-and-revert cycles: I reverted three real changes one at a
time, rebuilt each time, and the page stayed broken — because **every one of
those runs was measuring the same cached bundle**. Reverting to a pristine
library did not fix it either, which is the moment the cache should have been
the suspect rather than the code.

```
docker exec -u www-data nextcloud php occ maintenance:repair   # "JS cache cleared"
```

Then a normal navigate loads the rebuild. This is cheaper than `browser_close`
because it does not cost a re-login, and unlike a hard refresh it fixes it for
every client.

🔑 **A blank page after a rebuild is a CACHE hypothesis before it is a code
hypothesis.** The tell that it is not your code: reverting your change does not
help. If a revert does not restore a working page, you are not measuring your
change at all.
