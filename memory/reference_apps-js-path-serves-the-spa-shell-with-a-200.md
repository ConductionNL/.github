---
name: apps-js-path-serves-the-spa-shell-with-a-200
description: "/apps/<app>/js/<file> is answered by the PHP router with the SPA shell as 200 text/html, so a bundle check passes on an app shipping no bundle"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6dd7d729-c1e7-4fb0-9e2e-ca278a033932
  modified: 2026-09-11T07:21:02.322Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

**`/apps/<app>/js/<file>` is intercepted by Nextcloud's PHP router and answered
with the SPA SHELL: status 200, content-type `text/html`.** The file is served
from the app's real webroot instead. Measured 2026-09-11, same file, both paths:

```
/apps/humaniq/js/humaniq-main.js          200 text/html      <- the SPA shell
/custom_apps/humaniq/js/humaniq-main.js   200 text/javascript <- the file
```

🔑 **So a test that fetches the `/apps/...` path and checks only `res.ok()`
passes against an app that ships no bundle at all.** I wrote exactly that test,
to catch exactly that defect, in the same change that fixed it.

**The rule for asserting a static asset exists:** require the CONTENT TYPE, not
the status. Try the real webroots (`/custom_apps/<app>/…`, `/apps-extra/<app>/…`)
and refuse a body starting with `<!DOCTYPE`. On failure print every path tried
and what each answered, or the next reader learns nothing from the red.

This is also why webpack's `output.publicPath` is `'auto'` in these apps: lazy
chunks requested from `/apps/<app>/js/…` get the shell HTML instead of JS, and
the symptom is an empty `<main>` rather than a 404.

Instance of [[a-green-instrument-is-not-a-present-feature-adr-115]].
