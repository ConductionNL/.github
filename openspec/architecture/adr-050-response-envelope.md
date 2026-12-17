# ADR-050 — JSON response envelope conventions

> **Keeps ADR-050; a second document shared this number until 2026-08-26.**
> [Spectr — market intelligence as a fully configured app](adr-104-spectr-market-intelligence-app.md) also claimed `ADR-050` and is now **ADR-104**. This document keeps
> the number because the fleet's citations of "ADR-050" overwhelmingly mean it.
> A pre-2026-08-26 citation reading "ADR-050" may still intend ADR-104 — check the
> surrounding sentence.

## Status

Accepted

## Date

2026-07-03

## Context

Controllers in Conduction apps drift on how they wrap successful and error responses. Two shapes coexist:

- **Wrapped envelope**: `['message' => 'ok', 'data' => $result]` — e.g. `DirectoryController::synchronize()` at opencatalogi HEAD.
- **Bare payload**: `$result` returned directly — e.g. `ListingsController::add()` at the same HEAD.

The two shapes on sibling endpoints break the frontend contract: `AddDirectoryModal.vue` had to ship `response.data.data ?? response.data` in opencatalogi PR #81 to survive the routing swap between them. Surfaced in review as F1 on that PR.

The frontend also has no reliable rule for extracting error text: `body.message`, `body.error`, `body.data.error` are all in flight across different controllers. Opencatalogi PR #79 shipped an error cascade `body?.data?.error || body?.error || body?.message || HTTP ${status}` — the fact that the cascade needs four fallbacks is the diagnostic.

## Decision

Every mutating and non-trivial-read controller endpoint in a Conduction app returns a **flat, purpose-shaped payload** — no `{message, data: $r}` envelope, no other wrapper. Structure:

**Success** (2xx): the resource, an operation report, or a list — whatever the endpoint's OpenAPI-like shape says. No `message` field on success.

```php
return new JSONResponse($result, Http::STATUS_OK);
```

**Error** (4xx / 5xx): `{message, error?}` where:

- `message` — always present, human-readable, localised via `IL10N::t()`. This is what the UI shows.
- `error` — optional, machine-readable slug (`kebab-case`) for programmatic dispatch. Not localised.

```php
return new JSONResponse(
    ['message' => $this->l10n->t('Listing not found'), 'error' => 'listing-not-found'],
    Http::STATUS_NOT_FOUND,
);
```

No nested `data.error` for errors — that shape was an accident of AppFramework middleware wrapping and should not be relied on by new code.

### Scope

- Applies to every `@NoAdminRequired`, `#[AuthorizedAdminSetting]`, and `#[PublicPage]` endpoint in `lib/Controller/*.php`.
- Legacy endpoints that already return the wrapped shape stay as-is until their next material change; then they align.
- OCS endpoints (`OCSController`) are outside this rule — the OCS spec defines the envelope.

### Enforcement

`hydra-gate-response-envelope-consistency` (future) — verifies controllers within the same app return the same envelope shape on the ADDED/MODIFIED endpoints of a PR. Diff-scoped per ADR-020. Not landed in this ADR's initial batch; ships when a second app hits the same finding.

For now the ADR is normative; reviewers cite it inline against controllers that ship a wrapped envelope on a new endpoint.

## Consequences

- New endpoints have one clear shape; frontends stop cascading through 4 error-body keys.
- Migration of legacy wrapped endpoints happens opportunistically (next material change), so no big-bang refactor.
- Frontend error-handling recipe simplifies to `body.message || \`HTTP ${res.status}\`` — one fallback, aligned with what NC's JSONResponse serialisation naturally produces.

## Related

- ADR-002 (API) — the ADR this one extends.
- ADR-051 (controller exception translation) — the sibling error-path ADR.
- opencatalogi PR #81 review — the diagnostic case.
