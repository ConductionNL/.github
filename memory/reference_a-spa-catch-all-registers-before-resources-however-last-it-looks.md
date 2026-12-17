---
name: a-spa-catch-all-registers-before-resources-however-last-it-looks
description: "A /{path} SPA catch-all placed LAST in routes.php still shadows every api/ resource route, answering JSON callers the SPA shell with HTTP 200"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-09-01T10:42:18.208Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Adding a `dashboard#catchAll` at `/{path}` with `'requirements' => ['path' => '.+']`
as the **last entry of the `routes` array** still swallowed all seventeen of
zaakafhandelapp's `api/...` resource routes. Shipped and merged in #615; found
only when probing the API by hand days later. Fixed by `'(?!api/).+'` (#619),
and the same lookahead went into `\OCA\OpenRegister\AppHost\Routes::catchAllRoute()`
so no future adopter of `Routes::standard()` inherits it.

**Two independent reasons "it's last" is not protection:**

1. `RouteParser::parseDefaultRoutes()` (`lib/private/AppFramework/Routing/RouteParser.php`)
   does `processIndexRoutes($routes)` and only THEN
   `addCollection(processIndexResources($routes))`. Symfony matches in insertion
   order, so **every** entry of `routes` — the catch-all included — registers
   ahead of **every** route generated from a `resources` block. Ordering within
   `routes` cannot help; the two arrays are different phases.
2. `.+` overrides Symfony's default per-segment requirement `[^/]+`, so it
   matches slashes and eats multi-segment paths like `api/zrc/zaken`.

**Why nothing caught it:** the catch-all serves the SPA shell with **HTTP 200**.
A JSON caller receives 200 + `text/html` — no 404, no 500, nothing logged. The
tell is that the response is *byte-identical to a nonsense path*: compare
`api/taken` against `zzz-nonsense`, and if they match, the catch-all is eating
it. See [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

**Verifying a fix needs a container restart, not `occ app:disable/enable`** —
the route cache is APCu-backed. Same trap as [[the-larpinq-catch-all-needed-a-container-restart]].
After the restart the API returned 500 `Unknown object type: taken` (a local
seeding gap) rather than HTML: the point is that app code RUNS again.

**Audit rule:** an app is exposed only if its `routes.php` declares BOTH a
`resources` block AND a catch-all. Across the 21-app fleet that was
zaakafhandelapp alone; `Routes::standard()` returns only `['routes' => …]`, so
an adopter with resources would have lost them outright instead.

Guard it as a **regex against real paths**, not as a literal string
(`tests/Unit/RoutesCatchAllTest.php`, and `RoutesTest::testCatchAllRequirementExcludesApiPaths`
in openregister) so it survives a rewrite of the spelling. Both were confirmed
to FAIL on the pre-fix `.+` before being trusted.
