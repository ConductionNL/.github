---
name: hydra-gate-controller-exception-translation
description: Enforce that every controller method calling a service which declares `@throws DoesNotExistException` (or NotFoundException, PermissionException, ForbiddenException, ValidationException) either wraps the call in a try/catch translating to `JSONResponse` with the appropriate HTTP status, OR declares the same `@throws` in its own docblock so the propagation is intentional. Observed 2026-07-03 on opencatalogi#86 — `destroy()` called OpenRegister's `deleteObject()` which explicitly re-throws `DoesNotExistException` on scope-mismatch; destroy() had no try/catch and no `@throws`, so the exact case the PR defended against surfaced as HTTP 500. Diff-scoped per ADR-020. Invoked by the builder before push, the reviewer's mandatory block, and the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, error-handling, controllers, adr-051]
---

## Purpose

Nextcloud's AppFramework does NOT auto-translate `\OCP\AppFramework\Db\DoesNotExistException` (or most domain exceptions) into 404 responses for regular AppFramework controllers — only `OCSException` on `OCSController` methods gets translated by `OCSMiddleware`. Any uncaught exception propagates through `Dispatcher.php:103-108` and NC's generic error handler renders HTTP 500.

Downstream services (OpenRegister's `ObjectService`, most `*Service` classes in Conduction apps) document expected throw shapes via `@throws`. Callers that don't handle those shapes silently turn them into 500 responses — the exact failure mode opencatalogi#86 hit on the very code path its scope-DELETE defense targeted.

This gate enforces the co-invariant: **if a controller method calls a service function that documents `@throws X`, the caller must either translate `X` to a `JSONResponse` (try/catch) OR document `@throws X` in its own docblock**.

## What is in scope

- Every method in `lib/Controller/*.php` that is changed by the PR (per ADR-020).
- For each such method, the gate scans the body for calls of shape `$this->{service}->{method}(...)` where `{service}` is a controller property AND `{method}` is documented with `@throws {Class}` in the service class.
- Only *documented* throws are considered — undocumented exceptions are on the service to fix (a separate concern).

Tracked exception classes:

- `\OCP\AppFramework\Db\DoesNotExistException`
- `\OCP\AppFramework\Db\MultipleObjectsReturnedException`
- `\OCP\AppFramework\Exception\NotFoundException`
- `\OCA\OpenRegister\Exception\PermissionException`
- `\OCA\OpenRegister\Exception\ValidationException`
- `\OCA\OpenRegister\Exception\ForbiddenException`
- `\OCA\OpenRegister\Exception\CustomValidationException`
- App-specific exceptions matching `*Exception` under `lib/Exception/`.

## The check

```bash
./scripts/run-hydra-gates.sh --scope-to-diff [--base origin/development] [app-dir]
# gate-49 line: [gate-49] controller-exception-translation: PASS | FAIL — N method(s) missing try/catch or @throws
```

Under the hood (current implementation — a coarse heuristic; NOT full symbol resolution):

1. For each changed controller file, `METHOD_RE` extracts every method — its docblock, name, and body.
   - **Known limitation:** `METHOD_RE`'s parameter matcher is `\([^)]*\)` (single-line). Methods with a multi-line parameter list (parameters split across `\n`) are silently skipped — the method won't appear in the scan at all. Treat this as a false-negative for now.
2. For each method body, look for `$this->{prop}->{method}(...)` calls. This is a proxy for "calls a service" — the gate does NOT resolve the property's actual type via `use` statements or the constructor, and does NOT load the service class to read its real `@throws`.
3. Accept the method as safe if EITHER:
   - the body contains `catch (... X ...)` for one of the tracked exception class-names (bare class-name match, no namespace resolution), OR
   - the method's docblock string contains one of the tracked exception class-names as substring (also bare).
4. Otherwise, flag the method as risky when its body invokes a name matching the OR-shape heuristic: `deleteObject`, `findObject`, `saveObject`, `updateObject`, `loadObject`, or `get(One|Object|Register|Schema)`. Any other method name — even one that genuinely throws — passes the gate.
   A risky name is only a guess. When the property's type is an app-local class or interface under `lib/`, the gate reads the method's own declaration there, following `extends` through composed interfaces (up to four levels): a docblock that names no `@throws` clears the call, and a declaration whose `@throws` types the method catches all of clears it too. No declaration, no docblock, or an uncaught declared type keeps the finding.
5. Log the failure with `{file}:{line}: {method}() calls a service method that may throw a tracked exception, but has no matching try/catch and no @throws declaration`.

Failures written to `/tmp/hydra-gate-controller-exception-translation.log`.

## Opt-out (deliberate)

Some methods intentionally let the exception propagate to the next layer — e.g. a controller that delegates entirely to a service orchestrator and re-declares `@throws` in the outer docblock is caught by step 3, but a wrapper that intentionally propagates without a `@throws` docblock (e.g. because the failure mode is guaranteed unreachable in this deployment shape) needs an explicit opt-out. Escape hatch:

```
[hydra-gate-controller-exception-translation exclude] <reason>
```

In the head commit message or PR body. Minimum 20 chars. Reviewers see the reason and can push back.

## Fix guidance

**Preferred** — translate to `JSONResponse` with the correct status:

```php
try {
    $result = $this->getObjectService()->deleteObject(
        uuid: (string) $id,
        register: $registerScope,
        schema: $schemaScope,
    );
} catch (\OCP\AppFramework\Db\DoesNotExistException $e) {
    return new JSONResponse(['success' => false], Http::STATUS_NOT_FOUND);
}
```

**Alternative** — if the caller intentionally lets the exception propagate (e.g. a service-orchestration method that's called from another controller), declare it in the caller's docblock:

```php
/**
 * @throws DoesNotExistException when the scoped object is not found
 */
public function destroy(...): JSONResponse
```

The declaration itself doesn't fix behaviour, but it signals to reviewers that the propagation is intentional and shifts responsibility for the translation to the next layer up.

## Guardrails

- Never treat this gate as a proof of complete exception coverage — the risky-method regex is deliberately narrow (OR-suffixed names only) and misses services whose method names don't match the shape.
- Never report a method outside the PR diff as a violation — enforcement is diff-scoped per ADR-020.
- Never advance a fix that only adds `@throws` to the outer docblock without a downstream translator — the declaration shifts responsibility, it doesn't fix the 500.
- Never treat an opt-out `<reason>` shorter than 20 characters as satisfied.

## Related

- ADR-051 (controller exception translation) — the ADR this gate operationalises.
- ADR-002 (API) — response contract.
- ADR-020 (`gate-scope-to-pr-diff`) — why untouched legacy methods don't block.
