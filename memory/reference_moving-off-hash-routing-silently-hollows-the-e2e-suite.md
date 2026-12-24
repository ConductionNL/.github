---
name: moving-off-hash-routing-silently-hollows-the-e2e-suite
description: Moving an app from hash routing to createWebHistory turns every test that navigates by location.hash into a no-op that still passes. Found in 4 apps; larpinq had 37 of 52 tests asserting against the dashboard while green.
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-09-01T16:11:47.044Z
  hub: hub_patterns-tests-and-e2e
  visibility: public
---

🔴🔥 **`location.hash = '#/x'` under `createWebHistory` navigates NOWHERE, and
nothing throws.** The URL gains a fragment and `hashchange` fires; the history
router does not listen to `hashchange`, so the route never changes. The test
stays on whatever page it was already on and runs its assertions there.

This is the worst possible failure shape: it is invisible in a green suite and
illegible in a red one.

- **Green suite**: if the assertions hold on the landing page (a sidebar, a
  shell, "body is not empty"), every test passes while testing nothing.
  **larpinq**: 37 of `spa-ui.spec.ts`'s 52 cases asserted against the dashboard
  while named for characters, events, players, skills, abilities, items,
  effects, conditions. **learniq** `pages.spec.ts`: 24 route tests whose only
  assertions were "body non-blank" and "no console errors" — both true of the
  dashboard, for every route, forever.
- **Red suite**: when the assertions do NOT hold there, the test fails ~20s
  later on a missing element, which reads as a broken feature. **keepiq** lost
  43 cases to `element(s) not found` on `.secret-list-item`; the vault was fine,
  the tests had never left the lock screen's landing page.

🔑 **Detect it**: `grep -rn "location\.hash\s*=" tests/` in any app whose
`src/main.js` says `createWebHistory`. Both must be true; either alone is fine.
⚠️ The helper's DOCBLOCK will still say "the router runs in hash mode" — that
sentence is how it survives review after the migration. Do not trust it, grep
`src/main.js`.

🔑 **Fix**: push through the router, which navigates in place (required when the
app holds state in memory — keepiq's vault CryptoKey dies on any reload):

```js
const host = document.querySelector('#<mount-id>')   // varies per app!
const router = host?.__vue_app__?.config?.globalProperties?.$router
if (router) { router.push(p); return }
// fallback: drive the popstate listener createWebHistory actually installs
const base = window.location.pathname.match(/^(.*\/apps\/<id>)(?:\/|$)/)?.[1] ?? ''
window.history.pushState({}, '', `${base}${p}`)
window.dispatchEvent(new PopStateEvent('popstate', { state: {} }))
```

Mount ids differ: keepiq `#keepiq-app`, larpinq `#content`, learniq
`#learniq-app`. Read `app.mount(...)` in `src/main.js`.

🔴 **Then add the assertion that keeps it fixed**, or it silently returns:

```js
await expect(page).toHaveURL(new RegExp(`/apps/<id>${path}/?$`))
```

vue-router's catch-all rewrites an unresolved location to `/`, so a navigation
that goes nowhere still satisfies everything downstream. ⚠️ Match WITHOUT the
`/index.php` prefix: the server redirects between the two URL forms, and pinning
the requested one fails on the redirect instead of on the route.

🔴🔥 **The sibling app bug: `createWebHistory(generateUrl('/apps/<id>'))` breaks
every deep link in the OTHER URL form.** Nextcloud serves the app under both
`/apps/<id>/…` and `/index.php/apps/<id>/…`, but `generateUrl()` returns only
the form the instance is configured for. A visitor arriving on the other form
has a pathname the router cannot strip its base from: no route matches, the
catch-all fires, and they land on the dashboard with **no error**. Measured live
on learniq 2026-09-01 — `/apps/learniq/courses` → Courses, but
`/index.php/apps/learniq/courses` → dashboard, for all 282 routes. Derive the
base from the pathname instead:

```js
const match = window.location.pathname.match(/^(.*\/apps\/<id>)(?:\/|$)/)
return match ? match[1] : generateUrl('/apps/<id>')
```

keepiq and larpinq already do this; learniq did not. It matters most for links
handed to people OUTSIDE the app (share/send tokens, emailed deep links), where
the sender's client decides the URL shape.

⚠️ **This is the CLIENT half. The SERVER half is
[[probe-the-spa-catch-all-do-not-grep-routes-php]]** — history mode also needs
the AppHost SPA catch-all or every deep link 404s. Both must be right.

🔑 **Do not infer which routes are dead from a failing test.** I read 23 live
learniq routes as deleted because they all failed, then curated a "correct"
list from that. They failed for the base bug above, not for existing. Ask the
running app instead:
`$router.resolve(p).matched.filter(m => !String(m.path).includes('pathMatch')).length > 0`.
See [[i-measured-the-wrong-version-three-times]].

Fixed 2026-09-01: pipelinq #1686, keepiq #596 (E2E green on the push run),
larpinq #660 (52/52 live), learniq (router base + spec).

🔴 **Escape the WHOLE metacharacter set in these URL assertions.** The obvious
`route.replace(/\//g, '\\/')` escapes slashes only and leaves `.`, `?`, `+`,
`(` and backslash live — CodeQL reports it **high severity**
(`js/incomplete-sanitization`), and a route containing `.` silently matches more
than it names. Use `route.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')`. Hit on
larpinq#663, fixed in #665.

🔑 **These fixes land in three shapes, and a sweep must look for all three:**
1. the navigation itself (`location.hash =` → router push),
2. the URL ASSERTION (`toHaveURL(/#\/x/)` → path), which fails ~15s later and
   reads as a broken page rather than a stale expectation,
3. the ROUTER BASE (`generateUrl()` → pathname-derived), which is the only one
   that is a real user-facing bug rather than a test-only one.
⚠️ Grepping for shape 1 alone leaves the suite red: larpinq needed #660 (shape 1)
AND #663 (shape 2) before its E2E went green.
