---
name: hydra-gate-csrf-cochange
description: Enforce that when a PR REMOVES `@NoCSRFRequired` / `#[NoCSRFRequired]` from a controller method, the SAME PR diff also updates every frontend caller of that endpoint so it sends a CSRF-satisfying header (`OCS-APIRequest:true`, `requesttoken`, or via `@nextcloud/axios`). Observed 2026-07-03 on opencatalogi#79 — the author dropped `@NoCSRFRequired` on `destroy()` but the delete-modal `fetch()` still sent no CSRF token, silently breaking the flow once the middleware took effect. Diff-scoped per ADR-020. **Enforcement requires `--scope-to-diff` mode** (full-repo runs silently PASS because the removal signal is derived from the diff). Invoked by the builder before push (in diff mode), the reviewer's mandatory block, and the fixer during retry.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, security, csrf, adr-005]
---

## Purpose

Nextcloud's `@NoCSRFRequired` annotation is a deliberate escape hatch — it makes an endpoint reachable from any origin without a CSRF token. When a security-hardening PR *removes* the annotation, the endpoint immediately starts rejecting any caller that doesn't send `requesttoken` (via `@nextcloud/axios`) or `OCS-APIRequest: true` (which satisfies NC's `Request::passesCSRFCheck()` bypass).

The failure mode: the backend is tightened, but a frontend caller still uses raw `fetch()` with no CSRF header. In manual QA this immediately manifests as a 412 CrossSiteRequestForgery error. In production it silently breaks the flow until a user hits it. Opencatalogi#79 shipped exactly this shape for two rounds before it was caught.

This gate makes the co-change explicit: **if the diff removes `@NoCSRFRequired` from a method, the diff must also touch every frontend caller of that endpoint.**

## What is in scope

- Any controller method in `lib/Controller/*.php` where the diff removes `@NoCSRFRequired` (docblock) OR `#[NoCSRFRequired]` (attribute).
- Frontend callers under `src/**/*.{vue,js,ts}` that hit the endpoint's route path.

## The check

```bash
./scripts/run-hydra-gates.sh --scope-to-diff [--base origin/development] [app-dir]
# gate-48 line: [gate-48] csrf-cochange: PASS | FAIL — N method(s) dropped @NoCSRFRequired without frontend co-change
```

Under the hood (current implementation — deliberately coarse):

1. `git diff -U0` on `lib/Controller/*.php` finds any REMOVED line matching `@NoCSRFRequired` or `#[NoCSRFRequired]`.
2. If at least one such removal is present, the gate greps the whole PR diff on `src/**/*.{vue,js,ts}` for any ADDED line containing one of:
   - `OCS-APIRequest`
   - `requesttoken` (any casing)
   - `@nextcloud/axios`
   - `getRequestToken`
3. If the count of matching added lines is zero, the gate fails.

This is a whole-diff signal — the gate does NOT do per-method route lookup or URL correlation. Any CSRF signal anywhere in the frontend diff satisfies the gate for all removals in the PR. That's cheap and catches the common case, but leaves a false-negative window: a diff that removes `@NoCSRFRequired` on method A and separately adds a CSRF header on an unrelated frontend caller B will pass. Tightening to per-method correlation is deferred until the false-negative rate justifies the added complexity.

Failures written to `/tmp/hydra-gate-csrf-cochange.log`.

## Opt-out (deliberate)

Sometimes dropping `@NoCSRFRequired` is intentionally paired with expecting callers to fail — e.g. deprecating a public federation endpoint where no admin UI ever called it. Opt out via:

```
[hydra-gate-csrf-cochange exclude] <reason>
```

In the head commit message or PR body. Minimum 20 chars.

## Fix guidance

Preferred: switch the frontend caller to `@nextcloud/axios`, which auto-injects the request token via its interceptor. One-line import change + method call.

Minimum: add `'OCS-APIRequest': 'true'` to the request headers — satisfies `passesCSRFCheck()` bypass and doesn't require any wiring changes.

Reference the migration in `AddDirectoryModal.vue` (opencatalogi PR #81) as the canonical `@nextcloud/axios` shape.

## Guardrails

- Never block a full-repo run — this gate is a no-op outside `--scope-to-diff` mode; enforcement requires a base ref.
- Never treat an opt-out `<reason>` shorter than 20 characters as satisfied.
- Never claim per-method URL correlation in log output — the current implementation is a whole-diff signal (see "Under the hood").

## Related

- ADR-005 (security) — the CSRF co-change rule this gate operationalises.
- Gate-5 (`hydra-gate-route-auth`) — validates every route has *some* auth annotation.
- Gate-9 (`hydra-gate-semantic-auth`) — validates the annotation matches the method's actual auth needs.
