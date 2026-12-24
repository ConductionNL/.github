---
name: hydra-gate-route-reachability
description: Detect controller methods that return a Response shape but have no entry in appinfo/routes.php (router 404 at runtime), and route entries whose target method does not exist on the named controller class (ReflectionException 500). Enforces ADR-029 invariants. Observed 2026-05-01 on openregister — 41 unrouted controller methods (`profile-actions`, `tmlo-metadata`, `file-actions`, `workflow-operations`, `nextcloud-entity-relations`) phantom-ticked `[x] Register route` boxes, plus 4 routes pointed at `Settings\SolrManagement` methods that actually lived on `Settings\ConfigurationSettings` after a namespace refactor. Invoked by the builder before push, by the reviewer as part of the mandatory mechanical block, and by the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, route-reachability, adr-029, pre-runtime]
---

## Purpose

Per ADR-029 (`Mechanical gate for controller-route reachability`), every NC controller endpoint has **two halves** that must agree:

1. The controller class exposes a `public function`.
2. `appinfo/routes.php` registers a `'name' => 'controller#method'` entry.

When the halves drift, the bug never surfaces in static review — PHPCS/Psalm don't cross-reference the two files — but the runtime impact is severe: missing route → NC router returns HTTP 404 with an opaque "page not found" body; missing method on routed target → NC instantiates the controller via reflection then throws `ReflectionException: Method X does not exist`, surfacing as HTTP 500 with a stack trace in the user's browser. Both classes are visible from the first manual smoke test, but only **after** the PR has merged. ADR-008's Postman/curl smoke check is advisory — this gate enforces it mechanically.

The two invariants:

- **Invariant 1** — every `public function` in `lib/Controller/**/*Controller.php` whose return type contains `Response` MUST have a matching `'controller#method'` route entry.
- **Invariant 2** — every `'name' => 'controller#method'` entry in `appinfo/routes.php` MUST resolve to a `public function method(` on the named controller class file (`lib/Controller/{Cap(controller)}Controller.php`, or `lib/Controller/Settings/{Cap(suffix)}Controller.php` for backslash-namespaced slugs).

**Observed pattern (openregister 2026-05-01):**

- 41 controller methods returning `JSONResponse`/`DataResponse`/`Response` shipped without a route — the spec checklist ticked `[x] Register route` but the developer forgot to actually add it. Examples: `ProfileActionsController::index`, `TmloMetadataController::create`, `FileActionsController::*`, `WorkflowOperationsController::*`, `NextcloudEntityRelationsController::*`.
- 4 routes referenced `'Settings\\SolrManagement#getObjectCollectionFields'` after the method had moved to `Settings\\ConfigurationSettings` during a Q1 namespace refactor — `'Settings\\SolrManagement#getObjectCollectionFields'` still resolved at route-load (the class existed) but threw `ReflectionException` on first dispatch.

Both classes ship dead/broken code that lights up only on the first user click after deploy.

## Check

The gate is bash-only — no Python helper. Logic lives inline in the `conduction/hydra-gates` runner (Gate 14). Outline:

1. **Resource auto-routes** — entries inside the top-level `'resources' => [ 'Foo' => […], … ]` block in `appinfo/routes.php` auto-generate `index/show/create/update/destroy` on the named controller. Methods on those controllers are excluded from Invariant 1 (they're routed implicitly). Resource keys are lowercase-first-char'd (`'Registers'` → `registers`) to match NC's slug convention.

2. **Invariant 1 (controller → route)** — walk `lib/Controller/**/*Controller.php`. For each file:
   - Derive the route slug from the path (`lib/Controller/Foo/BarController.php` → `Foo\\Bar`, `lib/Controller/BazController.php` → `baz`).
   - Skip if the slug matches a resource auto-route key.
   - For every `public function name(` whose body header contains `: …Response` (within 12 lines of the signature, or before the opening `{`), check that `'<slug>#<name>'` appears literally in `appinfo/routes.php` via `grep -qF`.
   - Helper-prefixed names (`helper*`, `assert*`, `validate*`, `guard*`, `ensure*`, `prepare*`, `format*`, `render*`) are excluded by convention — those are internal, not endpoints.
   - Missing route → log `<file> method=<name> expected_route='<slug>#<name>' rule=missing-route`.

3. **Invariant 2 (route → controller)** — `grep -oE` for every `'name' => 'X#Y'` entry. For each:
   - Resolve the controller slug to a file path: `Settings\\Foo` → `lib/Controller/Settings/FooController.php`; `snake_case` → `CamelCaseController.php`; bare slug → `CapSlugController.php`.
   - Skip if the file doesn't exist — gate-5 (route-auth) already flags missing controller files; skipping here avoids duplicate failures.
   - **Diff-scope guard**: skip if the controller file isn't in `CHANGED_FILES` (ADR-020).
   - Grep the file for `^[[:space:]]*public function <method>[[:space:]]*\(`. Missing → log `<file> route='<ctrl>#<method>' rule=method-not-found-on-target-controller`.

4. **Fail count + log path** — `_fail 14 "route-reachability" "<n> unrouted method(s) or wrong-target route(s) — see /tmp/hydra-gate-route-reachability.log"`.

Run from the gate runner:

```bash
bash scripts/run-hydra-gates.sh route-reachability
# or to see full output
SCOPE_TO_DIFF=0 bash scripts/run-hydra-gates.sh route-reachability
```

## Fix action

Two legitimate outcomes, depending on which invariant fired:

1. **Invariant 1 (unrouted method)** — add the entry to `appinfo/routes.php`:

   ```php
   ['name' => 'profile_actions#index',    'url' => '/api/profile-actions',    'verb' => 'GET'],
   ['name' => 'profile_actions#create',   'url' => '/api/profile-actions',    'verb' => 'POST'],
   ['name' => 'profile_actions#show',     'url' => '/api/profile-actions/{id}', 'verb' => 'GET',    'requirements' => ['id' => '\d+']],
   // …
   ```

   If the method genuinely doesn't need a route (it's an internal helper that escaped the helper-prefix convention), **rename it** so the name signals intent (`assertHasProfileAction`, `prepareProfileActionPayload`, etc.) rather than adding a no-op route.

2. **Invariant 2 (wrong-target route)** — find the new home of the method:

   ```bash
   grep -rn "public function getObjectCollectionFields" lib/Controller/
   # lib/Controller/Settings/ConfigurationSettingsController.php:142
   ```

   Update the route entry to point at the actual class:

   ```php
   // BEFORE
   ['name' => 'Settings\\SolrManagement#getObjectCollectionFields', ...],
   // AFTER
   ['name' => 'Settings\\ConfigurationSettings#getObjectCollectionFields', ...],
   ```

   If the method was deleted on purpose, remove the route entry and any frontend caller. Don't leave the route entry pointing at a phantom method — it's a runtime 500 waiting to fire.

After fixing, re-run the gate (`bash scripts/run-hydra-gates.sh route-reachability`) and confirm zero findings.

## Scope + false positives

- **Resource auto-routes always escape Invariant 1.** A controller listed under `'resources' => [ 'Foo' => [...] ]` has `index/show/create/update/destroy` generated by NC — no explicit `'foo#index'` entry needed. The gate maps the resource block keys to lowercase-first-char slugs and excludes those controllers from the explicit-route check.
- **Helper-prefixed method names escape.** Methods named `helper*`, `assert*`, `validate*`, `guard*`, `ensure*`, `prepare*`, `format*`, `render*` are assumed to be internal — they may still return `Response` (e.g. a render helper returning a `TemplateResponse`) without being an endpoint.
- **Invariant 2 only enforces on changed controller files** (ADR-020 PR-scope). A route entry pointing at an unchanged controller with a missing method is pre-existing debt — gate-5 / runtime smoke tests cover that path. This prevents the gate from bouncing PRs over debt the author didn't introduce.
- **Magic dispatch** (`__call`, runtime reflection routing) is not detected. Rare for NC controllers; if you hit a false positive, add a docblock `@route ...` annotation upstream and adapt this gate (or add the explicit method stub).
- **Settings namespace** uses backslash slugs (`'Settings\\Foo#bar'`). The path resolver handles `Settings\\Foo` → `lib/Controller/Settings/FooController.php`, and the route-name grep handles backslash escaping correctly. snake_case slugs (`'profile_actions#index'`) map to `lib/Controller/ProfileActionsController.php`.

## Implementation notes

- Logic lives inline in the `conduction/hydra-gates` runner as Gate 14 (no separate Python helper). The two invariants share the controller-name → file-path resolver and the resource-auto-route exclusion set, so co-locating in the bash gate was simpler than splitting across files.
- Output log: `/tmp/hydra-gate-route-reachability.log` (one finding per line, format `<file> method=… expected_route='…' rule=missing-route` or `<file> route='…' rule=method-not-found-on-target-controller`).
- Honors `SCOPE_TO_DIFF=1` / `CHANGED_FILES` for PR-scoped runs per ADR-020.
- ADR-029 is the canonical reference for the why; this skill is the operational fix-it guide.

## Sample output

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-route-reachability.log` so the builder/reviewer can read line-by-line and apply Fix actions deterministically. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.
