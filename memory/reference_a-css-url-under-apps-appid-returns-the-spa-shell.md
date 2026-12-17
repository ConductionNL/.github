---
name: a-css-url-under-apps-appid-returns-the-spa-shell
description: "/apps/<appid>/css/x.css answers 200 with text/html (the SPA catch-all), while /custom_apps/<appid>/css/x.css answers 200 with text/css; probing for 200 alone proves nothing."
metadata:
  node_type: memory
  type: reference
  originSessionId: cca4decf-4691-4f3d-b405-8aa0e0c27b06
  modified: 2026-09-06T09:40:08.736Z
  hub: hub_ci-probe-design
  visibility: public
---

Serving a static file from an app's own directory, measured on the dev instance
2026-09-06:

```
/custom_apps/hermiq/css/companion.css   200  text/css          <- the real file
/apps/hermiq/css/companion.css          200  text/html; ...    <- the SPA catch-all
```

Both are **200**. I probed the pretty path first, saw 200, and concluded it was served.
It was not: the app's own SPA catch-all route matched and returned the app shell HTML.
A stylesheet linked at that URL would be fetched, ignored as the wrong MIME type, and
the component would render unstyled with no error anywhere.

**🔑 CHECK `content_type`, NOT THE STATUS.**
`curl -s -o /dev/null -w '%{http_code} %{content_type}\n'`

**Build the URL with `generateFilePath(app, type, file)`** from `@nextcloud/router`. It
resolves apps-vs-custom_apps itself and produced the correct `/custom_apps/...` form.
`src/publicPath.js` already uses it for the JS chunks for exactly this reason.

Do NOT use `new URL('../css/x.css', import.meta.url)` in a webpack bundle for this, and
do not hand-write `/apps/<id>/...`.

This is the same shape as [[a-fixed-element-inside-app-content-loses-to-the-app-navigation]]
in one respect: the wrong answer renders, reports success, and only looks wrong.

Found while fixing [[style-loader-inlines-a-stylesheet-into-an-always-loaded-script]].
