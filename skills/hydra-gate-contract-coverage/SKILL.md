---
name: hydra-gate-contract-coverage
description: Enforce a contract test on every NEW public endpoint. A controller method ADDED in a PR that is registered in appinfo/routes.php and publicly reachable (#[PublicPage] / #[NoAdminRequired]) must be referenced by a Newman/Postman collection assertion (tests/integration/*.postman_collection.json) OR a PHPUnit controller test (tests/**), OR carry a reason-bearing `@contract exclude {reason}`. Diff-scoped per ADR-020 so untouched legacy endpoints never block a PR. Gate-25 in run-hydra-gates.sh.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, contract-test, newman, phpunit, adr-020, adr-002]
---

## Purpose

A controller method that is freshly **registered as a route** AND publicly reachable is a new network-facing surface — anyone (or any authenticated user) can hit it. The wire contract of that endpoint (its URL, method, request/response shape, auth posture) MUST be pinned by an automated test before it merges, so a later refactor cannot silently change the contract under existing clients.

This gate enforces that **going forward, mechanically**: any controller method whose declaration line is ADDED in the PR, that has a matching `appinfo/routes.php` entry, and that carries `#[PublicPage]` / `#[NoAdminRequired]` (or the legacy docblock tags), must be covered by a Newman collection assertion that hits its route OR a PHPUnit controller test that exercises it — OR carry an intentional, reason-bearing `@contract exclude <reason>`.

Gate-25 is the **API-layer** companion to gate-19 (`check_e2e_coverage.py` — UI layer) and gate-16 (`check_spec_coverage.py` — code↔spec). Together they complete the spec → code → UI-test → API-test traceability loop: a newly-exposed endpoint cannot reach `development` without a proof that its contract holds.

Untouched legacy endpoints in unchanged files are never flagged (ADR-020 — gates scope to the PR diff).

## What is in scope

An endpoint is flagged only when **all** of these hold:

- The controller method's **declaration line** falls on a line ADDED in the diff (a brand-new method, not just an edited body). Existing endpoints are out of scope.
- The method is **public** (`public function ...`).
- A route entry `'name' => '<controller>#<method>'` for it exists in `appinfo/routes.php`.
- The method carries a **public-reachability** attribute: `#[PublicPage]`, `#[NoAdminRequired]`, `@PublicPage`, or `@NoAdminRequired`.

**Not in scope** (never flagged):

- Admin-only endpoints (no `#[PublicPage]` / `#[NoAdminRequired]` — NC's SecurityMiddleware already makes them admin-only by default).
- Methods that exist but are not registered in `appinfo/routes.php` (unreachable — gate-14 route-reachability owns those).
- Edited bodies of pre-existing endpoints.

## What counts as coverage

An in-scope endpoint `<controller>#<method>` is covered when **any** of:

1. **Newman / Postman** — a `*.postman_collection.json` under `tests/integration/` contains a request whose `raw` URL includes the endpoint's route path (placeholder segments like `{id}` are stripped before matching), OR a request whose `name` contains the method name.
2. **PHPUnit** — a `*Test.php` under `tests/` calls the method (`->method(`).
3. **`@contract <ref>`** — the method's docblock carries an explicit pointer to its contract test, e.g. `@contract tests/integration/widgets.postman_collection.json`.

## The compliant markers

```php
/**
 * List widgets for the current user.
 *
 * @contract tests/integration/widgets.postman_collection.json
 */
#[NoAdminRequired]
public function listWidgets(): JSONResponse { ... }
```

Or, when the endpoint genuinely should not have a contract test:

```php
/**
 * Internal liveness probe.
 *
 * @contract exclude internal health probe, covered by infra smoke test
 */
#[PublicPage]
public function health(): JSONResponse { ... }
```

**`@contract exclude` requires a reason.** A bare `@contract exclude` (no text) is NOT compliant — it is flagged exactly like a missing test, so deliberate waivers stay auditable.

## Check

Run via the shared script (diff-scoped automatically):

```bash
./scripts/run-hydra-gates.sh [--scope-to-diff] [--base origin/development] [app-dir]
# gate-25 line: [gate-25] contract-coverage: PASS | FAIL — N new public endpoint(s) ...
```

Direct invocation:

```bash
# Gate mode (diff-scoped, exit code = uncovered-endpoint count):
HYDRA_GATE_BASE_REF=origin/development python3 scripts/lib/check_contract_coverage.py [app-dir]

# Report mode (lists every new endpoint + its coverage state as JSON, exits 0):
python3 scripts/lib/check_contract_coverage.py [app-dir] --mode report
```

## Fix action

For each flagged `<controller>#<method>`:

1. **Write a Newman assertion.** Add a request to a `tests/integration/<area>.postman_collection.json` collection that hits the endpoint's route (the same `'url'` from its routes.php entry) and asserts the response status + body shape. This is the preferred form for REST contracts (ADR-002 / ADR-008 — API/contract assertions belong in Newman, not Playwright).
2. **Or write a PHPUnit controller test.** Add a `tests/Unit/Controller/<Name>ControllerTest.php` that constructs the controller and calls `->method(...)`, asserting the returned Response.
3. **Not contract-testable?** Add `@contract exclude <reason>` to the method docblock with a concrete reason (`internal probe`, `covered by infra smoke test`, `deprecated-pending-removal`). Never a bare `@contract exclude`.

This is a **bounded, mechanical fix** — always in-scope for the builder and reviewer. Do not emit a verdict with `gate-25 contract-coverage: FAIL` still present.

## Known pitfalls

- The gate keys off the route **slug**: `lib/Controller/WidgetController.php` → `widget`; `lib/Controller/Settings/FooController.php` → `Settings\foo`. The route `'name'` must use that exact slug or the gate won't see the registration (and gate-14 route-reachability will independently flag the mismatch).
- Newman matching is by **URL path fragment** — `/api/widgets` matches a request whose raw URL contains `/api/widgets`. If your collection uses an environment variable for the whole path, add the method name to the request `name` so the name-based fallback matches.
- Only **new** endpoints are gated. Adding a new route entry that points at a **pre-existing** method does not trip the gate — but it still should get a contract test; gate-25 is a floor, not a ceiling.
- Admin-only endpoints are intentionally out of scope. If an endpoint should be public, add the attribute — then gate-25 will (correctly) require a contract test.

## ADR references

- **ADR-020** — gates scope to the PR diff, not the whole repo.
- **ADR-002** — API design (REST, Common Ground); contracts pinned by Newman.
- **ADR-008** — testing layers (Newman for API/contract, Playwright for UI).
- Companion gates: `hydra-gate-e2e-coverage` (gate-19, UI), `hydra-gate-spec-coverage` (gate-16, code↔spec), `hydra-gate-route-reachability` (gate-14, route ↔ method).
