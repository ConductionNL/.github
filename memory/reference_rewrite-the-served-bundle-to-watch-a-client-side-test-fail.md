---
name: rewrite-the-served-bundle-to-watch-a-client-side-test-fail
description: "Rewrite the served bundle to watch a client-side test fail"
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---
# Rewrite the served bundle to watch a client-side test fail

**2026-09-12, dossiq #2543.** Ten citation repairs needed mutation checks and the
permission to mutate PHP on the shared instance was still pending. Seven of them
did not need it: the requirement was enforced in the browser, and Playwright's
`page.route` can rewrite the served bundle on its way into the browser. The
broken code really runs, nothing on disk moves, and no other session's instance
is touched. Tool: `tests/e2e/helpers/mutate-bundle.ts` in dossiq.

## The three things that make it honest

**1. Count the replacements and throw on zero.** A route that matched nothing
leaves the real code running and hands back a green worth exactly as much as a
test that never ran. `mutateBundle` returns a handle whose `assertApplied()` is
called after the navigation, because a throw inside a `page.route` handler runs
off the test's call stack and is swallowed.

**2. A MUTATION THAT LANDS AND CHANGES NOTHING IS THE ONE THAT LOOKS MOST LIKE A
PASSING TEST.** The scariest result of the session: stripping
`initiatorDisplayName` from the `facets` block of the OpenRegister objects
response matched (count > 0) and the sidebar filter stayed on screen. The count
assertion passed and the test passed, and it proved nothing: the sidebar derives
its filters from the SCHEMA's `facetable` properties
(`CnFacetSidebar` -> `filtersFromSchema`), not from the response facets. Routing
`/apps/openregister/api/schemas/` and setting
`properties.<field>.facetable = false` reddened it immediately. **A green under a
mutation is only evidence once you have seen the mutation change the screen.**

**3. Anchor on what webpack does NOT rename.** The bundle is minified, so
identifiers move on every rebuild. Anchor on method names in object literals,
string literals and property names, and capture the minified identifiers with a
group. What worked:

    /readingDateText\(\)\{const (\w+)=\w+\(\w+\.comparedOn,this\.locale\)/
    /displayTitle\(\)\{return this\.objectDisplayName\|\|this\.resolvedTitle\}/
    /"integrationsSection":\["AvgRegisterLink",/
    /name:(\w+)\.t\("dossiq","Configuration"\)/

## The performance trap that reads as a product failure

Intercepting every `/dossiq/js/*.js` made `page.goto` on the Nextcloud dashboard
exceed its 45s budget, and the run failed as a **navigation timeout with no
assertion named** — which reads exactly like the app being broken. The app ships
well over a hundred lazily-loaded chunks (every date-fns locale is one), and each
interception is a fetch, a decode and a re-encode. Filtering INSIDE the handler
and calling `route.continue()` does not fix it: every request still routes
through Playwright. Narrow the MATCHER instead (`mutateBundle(page, muts, /shared-nc-vue/`)
so unmatched requests are never intercepted.

## Which requirements this cannot reach

API tests with no bundle in the request path, and anything decided in PHP. Those
stay unverified until the server-side permission lands; write the mutation point
and the assertion it must redden into the test's docblock rather than trading
down to a shape that gets past the refusal.

## Diagnosing a red that is not the mutation

Two of my mutated runs failed on `page.goto` timeouts. The decisive check was to
re-run the test UNMUTATED: it timed out too, `uptime` read a load average of 26
and `ps aux | grep -c "[p]laywright"` showed 22 processes from another session.
Contention, not the change. Never `pkill -f playwright`.
