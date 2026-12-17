---
name: probe-the-spa-catch-all-do-not-grep-routes-php
description: "Before moving an app off hash routing, REQUEST a sub-path and read the status — grepping routes.php for catchAll/AppHost named the wrong app. larpinq 404s; zaakafhandelapp (which the grep flagged) is fine."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-09-01T05:23:34.113Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **History-mode routing fails at the SERVER, not in the app.** A vue-router
`createWebHistory` app needs the OpenRegister AppHost SPA catch-all
(`Routes::standard()` adds `dashboard#catchAll` for `/{path}`) to serve the SPA index
on any sub-path. Without it, every deep link and every RELOAD on a sub-path 404s —
which is why fleet apps fell back to hash mode in the first place (fleet #133).

⚠️ **Do not decide this by reading `appinfo/routes.php`.** `Routes::standard()` installs
the catch-all without the string `catchAll` appearing anywhere, so a grep for
`catchAll|AppHost` measures whether the file *mentions* it, not whether the route exists.
Measured 2026-09-01, the grep named the WRONG app:

| app | grep said | the live probe said |
|---|---|---|
| zaakafhandelapp | `AppHost=0` — looked risky | **200, serves the SPA** |
| larpinq | `AppHost=1` — looked fine | **404 on every sub-path** |

**The check that settles it** — request a sub-path that only history mode would produce
(under hash routing the server never sees it) and read the status:

```js
await page.goto('http://localhost:8080/apps/<app>/<some-route>')  // 200 + app shell = safe
```

Measured for the 7 hash-mode apps: safe = openregister, opencatalogi, zaakafhandelapp,
pipelinq, keepiq, stackiq. **larpinq is the one that needs its catch-all added first.**

## What moves with the one-line source change

`createWebHashHistory` → `createWebHistory` is the whole source diff. The real work is
the TEST surface, because specs build URLs by hand:

- `gotoAppRoute()`-style helpers that do `` `${APP_BASE}#${route}` ``
- per-spec deep links (`` `${APP_BASE}#/modules/${id}` ``)
- smoke specs listing `'/index.php/apps/<app>/#/<route>'`

🔑 Grep `APP_BASE}#` and `<app>/#` across `tests/` before starting; miss one and that
spec navigates to the dashboard instead of the surface it asserts on, which reads as a
render bug.

🔑 **Reloading a deep link is the acceptance test**, not just visiting one: visiting can
be client-side routing, but a reload forces the server to answer the sub-path itself.

Done for stackiq 2026-09-01 (softwarecatalog, `feat/stackiq-history-routing`).
Related: [[i-measured-the-wrong-version-three-times]],
[[grep-for-a-setting-matched-the-comment-about-it]].
