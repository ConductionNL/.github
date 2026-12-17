---
name: a-playwright-request-context-inherits-the-admin-session
description: "testing admin-gating in Playwright against Nextcloud needs an explicit empty storageState and httpCredentials send always, or both the anonymous and the non-admin leg silently test the wrong caller"
metadata:
  node_type: memory
  type: reference
  originSessionId: 24a9e268-e1c2-4c5d-90e6-ac14b5b127bc
  modified: 2026-09-06T08:21:50.261Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

Writing decidiq's first real admin-gating e2e test, **both** negative legs
silently tested the wrong caller before they worked. Neither failure named its
cause.

## 1. `playwright.request.newContext()` inherits `use.storageState`

The "anonymous" context arrived carrying the **admin session cookie** from the
project's `use.storageState`, so Nextcloud answered **412** (CSRF, no
`requesttoken`) instead of **401**. It reads as a broken guard.

```ts
const anon = await playwright.request.newContext({
  storageState: { cookies: [], origins: [] },   // load-bearing
})
```

## 2. `httpCredentials` is withheld until a `WWW-Authenticate` challenge

Playwright sends basic auth only **after** a 401 that offers a challenge.
Nextcloud's guard answers a bare 401 with no `WWW-Authenticate`, so the
credentials were never offered and every endpoint answered 401 — meaning the
"non-admin gets 403" leg was silently **re-testing the anonymous case**.

```ts
httpCredentials: { username, password, send: 'always' }
```

🔑 `curl -u` sends preemptively; Playwright does not. So a `curl` that proves
403 does NOT predict what the same request does from Playwright. I measured the
contract with curl first and still got both legs wrong.

## The measured contract (decidiq, four RequiresOrAdmin controllers)

| caller | status |
|---|---|
| anonymous | 401 |
| authenticated non-admin | 403 |
| admin, basic auth, no requesttoken | **412** (CSRF, not authorization) |
| admin session (`page.request`) | allowed |

⚠️ **Use GET to test authorization.** CSRF fires BEFORE the guard on POST, so a
POST answers 412 for everyone and hides the 403 entirely. See [[a-shared-route-table-declares-routes-the-app-cannot-serve]]
for the other half of this: a 412 is CSRF, never proof of a working store.

**A suite whose only account is an admin cannot tell "denies a non-admin" from
"denies nobody".** decidiq's seed now provisions an unprivileged account and
gates on it NOT being in the `admin` group, because if it were, every 403
assertion inverts and the spec passes while proving the opposite of its name.

**Browser navigation is worse (2026-10-04, portaliq palette e2e):** for `page.goto` in the browser context, Nextcloud's web UI ignores `httpCredentials` (HTTP Basic) entirely: every navigation answered the login form, and the test reported the symptom (a missing `designer-add-widget`). Log in through the form, as `app-chrome.spec.ts` does. portaliq's admin app uses `createWebHistory`, so its routes are real paths (`/index.php/apps/portaliq/pages/<id>/layout`); a `#/...` URL loads the app root (the dashboard).

- Same trap outside Playwright, 12-15 Oct 2026, openregister #4600: the CI integration collection carried the admin session into every request. The "activate somebody else's draft" step returned 200 and looked like a broken owner check, which held the PR for two days.
- With a real second user, the owner check held. The corrected tests then found real defects: a colleague could PATCH-overwrite someone else's draft, and the owner's own activation failed with multitenancy on.
- Prove which identity a request ran as before reporting an authorization hole.
