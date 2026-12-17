---
name: nextcloud-serves-its-login-page-with-http-200
description: "Nextcloud answers /login with 200 and basic auth does not authenticate a browser navigation, so a status-code assertion passes while sitting on the login screen"
metadata:
  node_type: memory
  type: reference
  originSessionId: c0c5d485-dfc3-4b5e-9df1-7fe144d23bab
  modified: 2026-08-28T18:36:12.248Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

Measured 2026-08-28 while writing a demo-environment Playwright suite. Three
separate ways a status code lies about a Nextcloud app page:

1. **An unauthenticated app URL answers `401`** on a completely healthy
   instance. `/apps/shillinq/` → 401, same URL with `-u admin:admin` → 200.
   I had written that unauthenticated curl into 21 demo docs and described it
   as the pass condition; a reader following it would conclude their demo was
   broken.
2. **The LOGIN page is served with HTTP 200.** A browser navigation that gets
   redirected to `/login?redirect_url=…` returns 200, so
   `expect(res.status()).toBe(200)` passes while the page shows the login form.
   Only an assertion on content or on `page.url()` catches it.
3. **Basic auth authenticates API routes but NOT a page navigation.** Playwright
   also withholds basic credentials until it sees a 401 *challenge*, and
   Nextcloud's 401 carries no `WWW-Authenticate`, so the retry never fires —
   `httpCredentials` needs `send: 'always'`, and even then a page navigation
   still lands on `/login`. Drive the login form for page tests.

Not every app has a page at all: `thematiq` declares
`<admin-section>theming</admin-section>` and ships no app route, so
`/apps/thematiq/` is 404 even authenticated. Its entry point is
`/settings/admin/theming`.

**Why:** the app decides whether it has anything to render only after Nextcloud
has already served the page shell, so the status code is settled before the
question is asked.

**How to apply:** never assert a bare status code against a Nextcloud app URL.
Assert on body content, and on `page.url()` not containing `/login`. Related:
[[a-verification-step-that-only-warns-is-not-a-check]],
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].
