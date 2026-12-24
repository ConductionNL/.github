---
name: hydra-gate-no-admin-idor
description: Detect controller methods with `#[NoAdminRequired]` / `@NoAdminRequired` that lack a per-object or admin authorization guard in the method body. Without a guard, any authenticated user can invoke the endpoint on arbitrary object IDs — classic IDOR (OWASP A01:2021 / ADR-005 Rule 3). Observed 2026-04-21 on decidesk#44 where 4 MinutesController methods shipped without guards.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, idor, no-admin-required, owasp-a01]
---

## Purpose

`#[NoAdminRequired]` / `@NoAdminRequired` removes the default admin-only posture — it opens the endpoint to every authenticated Nextcloud user. Without a per-object or explicit admin check in the method body, any authed user can invoke the endpoint with any object ID. Covered by ADR-005 + builder CLAUDE.md Rule 3.

A valid guard is ANY of:
- `OCSForbiddenException` thrown conditionally on the auth check
- `isAdmin(` check that returns/throws on fail
- A service method call starting with `authorize*` / `require*` / `ensure*` / `check*` that throws
- An explicit owner comparison using `->getUID()` against the object's `createdBy`/`assigneeUserId`/similar
- A `Http::STATUS_FORBIDDEN` / `Http::STATUS_UNAUTHORIZED` response — **or its numeric literal equivalent** `403` / `401` in response-construction position (`statusCode: 403` / `new JSONResponse($e, 403)`). The gate treats the literal identically to the constant; it does not widen what counts as a guard shape, only the spelling.
- `TemplateResponse` (SPA renderer — NC middleware already authenticates the session)
- A call to a helper that resolves to one of the above (see **Pattern 1** below)

If none of these patterns appear in the method body, the method is flagged — unless one of the two **delegated-guard patterns** applies.

### Pattern 1 — private guard-helper delegation (app-agnostic)

Real codebases centralise their authorisation one call-hop away: the routed method calls a same-class helper that performs the check (`$this->guardCase($id)`, `$denial = $this->requireAdmin(); if ($denial !== null) return $denial;`, `$this->assertMayAct($id)`). The gate runs a light two-pass:

1. Collect the class's **guard-bearing helpers** — a method is guard-bearing when its **name** reads like an auth predicate (`is*Admin` / `can*Access` / `has*Permission` / `assert*` / `guard*` / `deny*` / `verify*` / `authorize*` / `require*` / `ensure*` / `check*`) **or** its **body** performs a recognised auth action (throws, returns a 401/403/404, checks `isAdmin` / `getUser() === null`, …).
2. Clear any routed `@NoAdminRequired` method that **invokes** such a helper **before its first data mutation**.

A guard helper inherited from a trait that the class composes with `use <Trait>;` and that lives in the app's own `lib/` counts the same way (the trait's methods are judged by the same two tests); a trait that cannot be resolved adds nothing.

Conservative by design: the helper must actually exist in the class and be invoked; a bare method name is never assumed to guard, and a guard called only *after* the write still flags (`test_guard_helper_after_mutation_still_flags`).

### Pattern 2 — OpenRegister data-layer RBAC delegation (ADR-022)

Inside the OpenRegister app itself (`namespace OCA\OpenRegister`), a `@NoAdminRequired` method whose data access goes through `ObjectService` / `$this->objectService->` / a `*Mapper` has its per-object authorisation delegated to OR's register RBAC + multitenancy layer, which is enforced on every fetch/save. This also covers the one-hop case where a helper (e.g. `validateObject()`) does the `ObjectService` fetch and the routed method loads its object through it.

**Boundary (why this is safe):** Pattern 2 is scoped **strictly to the `OCA\OpenRegister` namespace**. Consumer/leaf apps (decidesk, pipelinq, …) that merely *call* `ObjectService` still need an explicit controller-level guard (or a Pattern-1 helper) — so the decidesk#44-style IDOR (`generateALVDraft` fetching via `objectService->findObject($id)` with no guard) is **never masked** in a leaf app. Only OR, which *owns* the RBAC data layer, gets the delegation. Regression-locked by `test_same_objectservice_access_OUTSIDE_or_namespace_still_flags`.

**Observed symptom (decidesk#44):** `MinutesController::generateALVDraft()` annotated `@NoAdminRequired` but the body went straight from receiving `$minutesId` to generating the draft. Any authenticated non-admin user could generate ALV drafts for any minutes object by guessing/iterating the ID. Same pattern on three other sibling methods in the same controller. Security reviewer flagged all four as CRITICAL; no path to applier pass.

## Step 1: Check

Gate-7 is implemented in `scripts/lib/check_no_admin_idor.py` — a brace-aware
Python helper that correctly handles nested `}` inside method bodies, function
return-type hints (e.g. `: TemplateResponse`), and the full exemption set.
`run-hydra-gates.sh` collects in-scope controller files and delegates to it:

```bash
# Run the full gate suite (gate-7 is included):
./scripts/run-hydra-gates.sh

# Or run only the no-admin-idor check on a single file:
python3 scripts/lib/check_no_admin_idor.py lib/Controller/ObjectsController.php
```

Violations are printed one per line in the format used by `run-hydra-gates.sh`:

```
lib/Controller/ObjectsController.php:42 method=show rule=no-auth-guard-in-body
```

## Step 2: Fix findings

Pick the pattern that matches the intended authorisation model:

### Admin + per-object ownership (most common for citizen/non-admin endpoints)

```php
use OCP\AppFramework\Http\Attribute\NoAdminRequired;
use OCP\IUserSession;
use OCP\AppFramework\OCS\OCSForbiddenException;

#[NoAdminRequired]
public function generateALVDraft(string $minutesId): JSONResponse {
    $user = $this->userSession->getUser();
    if ($user === null) {
        throw new OCSForbiddenException('Authentication required');
    }
    $minutes = $this->objectService->findObject(register: 'decidesk', schema: 'minutes', id: $minutesId);
    if ($minutes === null) {
        return new JSONResponse(['message' => 'Not found'], 404);
    }
    $this->authorizeMinutesMutation($minutes, $user);  // service method that throws on fail
    // … proceed with the draft
}
```

### Admin-only (when the endpoint is an admin tool that forgot the attribute)

```php
#[AuthorizedAdminSetting(Application::APP_ID)]
public function distributeALVMinutes(string $minutesId): JSONResponse { ... }
```

### Truly public

```php
#[PublicPage]
#[NoCSRFRequired]
public function publicState(string $id): JSONResponse { ... }
```

The gate passes on any of the three — it only fails when `NoAdminRequired` is present AND none of the recognised guard shapes appear.

## Scope + false positives

- **Read-only listing endpoints** that should be viewable by all authenticated users MAY legitimately have no admin/IDOR guard if the result is scoped by the authed user's identity downstream (e.g., always filtered by `userSession->getUser()->getUID()` inside the service). This gate doesn't see into service calls — if you hit a false positive, either: (a) add a `$user = $this->userSession->getUser(); if ($user === null) throw new OCSForbiddenException(...)` at the top of the controller method (always appropriate), or (b) demonstrate the per-object check lives in the service by calling `$this->service->authorizeRead($user)` so the gate recognises the pattern.
- **Protected/private methods** are skipped — only public entry points are analysed.
- **Constructors (`__construct`)** are skipped explicitly — they are never routed action endpoints, and the 20-line `#[NoAdminRequired]` look-back could otherwise catch a constructor sitting just below an annotated method. (Removed 2 false positives on launchpad, 2026-05-26.)
- **CORS preflight handlers** are exempt. A preflight (OPTIONS) request is unauthenticated by the CORS spec — the browser sends it without credentials before the real request — so adding an auth guard would *break* CORS. Two exemption rules apply (first match wins):
  1. **Name prefix**: any method whose name starts with `preflightedCors` (case-insensitive) is skipped. Fleet convention: `preflightedCors` / `preflightedCorsItem` / `preflightedCorsNested` etc. (false positives confirmed: opencatalogi 8x, openconnector 3x, 2026-05-27).
  2. **Body shape**: a method whose body only sets `Access-Control-*` headers / calls `applyCorsHeaders` with no object/data access (`findObject`/`findAll`/`ObjectService`/`Mapper`/`->save|delete|update|create|insert`) is also skipped. Catches oddly-named CORS-only handlers not covered by rule 1.
  Real endpoints that also emit CORS headers (e.g. an `index`/`show` that calls `findAll`/`findObject`) are **not** exempted — they keep the normal guard requirement.
- **Attribute vs docblock**: both forms are accepted. Apps mid-migration can use either.
- **Delegated guards** (Patterns 1 & 2 above) are now recognised. On a full OpenRegister `lib/Controller/` sweep this drops the count from **399 → 113** whole-repo false positives. The residual ~113 are dominated by (a) **domain-service delegation** — methods routing through an injected `*Service` (e.g. `dashboardService`, `searchTrailService`) rather than `ObjectService`/a `*Mapper`, which Pattern 2 deliberately does **not** clear (a domain service method could take an arbitrary id without RBAC), and (b) **external-gateway / integration proxies** (GitHub / GitLab / KVK / BRP look-ups, Deck / Calendar bridges) that take no OR object id — those are candidates for the reason-bearing `@no-admin-idor-exempt <reason>` tag. Some residual findings are genuine (e.g. `SearchTrailController::statistics` lacks the `requireAdmin()` guard its sibling `index` has) and should be fixed, not exempted.

## Guardrails

- Never add `#[NoAdminRequired]` to a mutation endpoint without pairing it with a per-object authorization guard.
- Never suppress this gate finding by removing the NoAdminRequired annotation — the endpoint then silently becomes admin-only, breaking non-admin flows.

## Verification

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-no-admin-idor.log` so the builder/reviewer can read line-by-line and apply Fix actions deterministically. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.
