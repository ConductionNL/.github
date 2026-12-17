# ADR-105 — Controller methods handle service `@throws` — translate to `JSONResponse` or re-declare

> **Renumbered ADR-051 → ADR-105 on 2026-08-26.** `ADR-051` was claimed by two
> documents at once. It stays with [Cross-app workflows hand off via canonical semantic primitives](adr-051-semantic-object-handoff.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-051"; this document moved to the
> next free number. Existing citations reading "ADR-051" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status

Accepted

## Date

2026-07-03

## Context

Nextcloud's AppFramework does not auto-translate most exceptions into HTTP responses. The `Dispatcher.php` catch-all wraps any `\Exception` and hands it to the middleware chain, but none of the shipping middlewares (`OCSMiddleware`, `SecurityMiddleware`, `SameSiteCookieMiddleware`, `RateLimitingMiddleware`) know how to translate `\OCP\AppFramework\Db\DoesNotExistException` to a 404 for a regular AppFramework controller — only `OCSMiddleware` translates `OCSException` and only when the controller extends `OCSController`.

The failure mode: a controller method calls a service function whose docblock declares `@throws DoesNotExistException` (or `ValidationException`, `PermissionException`, ...). The controller doesn't try/catch. In production, the documented failure surfaces as **HTTP 500** with the framework's generic error page — leaking a stack trace, breaking the frontend contract, and making the controller's own defensive intent unusable.

Reference case: opencatalogi PR #86 (WOO-515, DELETE scope). The PR was explicitly defensive — it scoped a listing DELETE to `(listing_register, listing_schema)` so a colliding UUID in a foreign register/schema would not be deleted by accident. OpenRegister's `ObjectService::deleteObject()` documents that path: on scope-mismatch it *re-throws* `DoesNotExistException` (see `ObjectService.php:1755–1760`) precisely so the caller can translate to 404. The controller had no try/catch and no matching `@throws`, so the exact case the PR defended against surfaced as HTTP 500.

## Decision

Every controller method that calls a service function documenting `@throws X` (for any X in the tracked-exception list below) must either:

1. **Translate** — `try { … } catch (X $e) { return new JSONResponse(…, Http::STATUS_…); }`, OR
2. **Declare** — carry `@throws X` in its own docblock, making the propagation intentional and shifting responsibility to the next layer up (rarely correct for a top-level controller — but valid for service-orchestration controllers).

### Tracked exceptions

The ADR is normative for these classes today. The list is small on purpose — mechanical enforcement (gate-49) only needs to catch the classes that regularly hit controllers.

- `\OCP\AppFramework\Db\DoesNotExistException` → **HTTP 404 not-found**
- `\OCP\AppFramework\Db\MultipleObjectsReturnedException` → **HTTP 409 conflict**
- `\OCP\AppFramework\Exception\NotFoundException` → **HTTP 404**
- `\OCA\OpenRegister\Exception\PermissionException` → **HTTP 403 forbidden**
- `\OCA\OpenRegister\Exception\ValidationException` → **HTTP 422 unprocessable-entity**
- `\OCA\OpenRegister\Exception\CustomValidationException` → **HTTP 422**
- `\OCA\OpenRegister\Exception\ForbiddenException` → **HTTP 403**
- `\OCA\OpenRegister\Exception\AppendOnlyException` → **HTTP 405 method-not-allowed**
- `\OCA\OpenRegister\Exception\ArchivalImmutableException` → **HTTP 405**
- App-specific `*Exception` classes under `lib/Exception/` — the app's ADR maintainer decides the mapping.

### Non-goals

- The ADR does not require catch-all on `\Throwable` or `\Exception` — those swallow bugs and hide root causes. Wrap specific documented shapes; let anything else propagate to the framework's 500 (with a proper log entry).
- The ADR does not require a matching NC middleware to auto-translate. Middleware translation is a per-shape decision that lives in NC core; app code should handle its own contracts.

### Canonical shape

```php
try {
    $result = $this->getObjectService()->deleteObject(
        uuid: (string) $id,
        register: $registerScope,
        schema: $schemaScope,
    );
} catch (\OCP\AppFramework\Db\DoesNotExistException $e) {
    return new JSONResponse(
        ['message' => $this->l10n->t('Listing not found'), 'error' => 'listing-not-found'],
        Http::STATUS_NOT_FOUND,
    );
}
```

Response envelope follows ADR-050.

### Enforcement

`hydra-gate-controller-exception-translation` (gate-49) — mechanical enforcement. Diff-scoped per ADR-020. Uses a name-heuristic on service-method calls (`delete*`, `find*`, `save*`, `update*`, `load*`, `get*Object`) to detect risky sites, then requires the caller to have a matching `catch` OR `@throws`. Fails otherwise.

## Consequences

- Controllers grow modest try/catch scaffolding around defensive paths. Cost: ~5–8 lines per branch. Benefit: no more `HTTP 500` on the defended path.
- Reviewers stop having to eyeball every service call to guess if an exception is possible. The rule is: if the service's `@throws` says X, the controller either handles X or declares X.
- Future ADRs that add new documented exceptions extend the mapping — this ADR is the anchor.

## Related

- ADR-002 (API) — the ADR this one extends.
- ADR-050 (response envelope) — the shape of the translated response.
- Gate-32 (`hydra-gate-controller-exception-translation`) — mechanical enforcement.
- opencatalogi PR #86 review — the diagnostic case.
