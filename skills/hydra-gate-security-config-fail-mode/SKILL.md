---
name: hydra-gate-security-config-fail-mode
description: Enforce that controllers reading security-relevant config keys via the config service's `getValueString('appid', 'security_key', '')` handle the empty-default case explicitly — either fail closed, log-warn, or top-of-method guard. Silently passing an empty value into a security check turns the defense off without any signal. Observed 2026-07-03 on opencatalogi#86 — empty `listing_register` OR `listing_schema` silently deactivated the WOO-515 scope-DELETE defense (OR's `ObjectService` requires BOTH register+schema non-null for scope enforcement). Diff-scoped per ADR-020.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, security, config, adr-049]
---

## Purpose

Nextcloud config values default to empty string (or a caller-supplied default) when unset. For non-security config keys this is fine — an empty theme name falls back to `default`, an unset feature-flag defaults to off. For security-relevant keys (RBAC scope IDs, allowed origins, allowed instance aliases, permission-check register scopes), an empty default means "no scope applied" — which is functionally identical to disabling the defense.

Opencatalogi#86 (WOO-515) is the reference case: `destroy()` reads `listing_register` and `listing_schema` via `getValueString(..., '')`, then passes both to OR's `deleteObject()`. But OR only activates scope enforcement when BOTH values are non-null (`$hasScope = ($register !== null && $schema !== null)`). Result: an unconfigured or half-configured install silently drops the defense with no log.

This gate requires that any read of a security-relevant config key is paired with an explicit fail-mode decision: fail closed (return early), log-warn, or an explicit `throw` on empty.

## What is in scope

- Every `$this->config->getValueString(...)` / `getValueBool(...)` / `getValueInt(...)` call in a changed controller or service file, where the KEY name matches one of:

  - `*register*`, `*schema*` (scope-defining register/schema config)
  - `*allowed_*`, `*whitelist*`, `*blocklist*`, `*allow_list*`
  - `*_secret*`, `*_key*`, `*_token*`
  - `*csrf*`, `*rbac*`, `*permission*`, `*auth*`
  - `instance_aliases`, `trusted_domains`, `trusted_proxies`

- For each such read, the gate verifies the return value is used in one of:
  - An immediate guard: `if ($value === '') { return new JSONResponse(...); }` or `throw new ...`
  - A logger call within 10 lines: `$this->logger->warning(...)` on the empty path
  - An explicit non-empty check before use: `if ($value !== '') { ... use ... }`

If the value is passed to a downstream call within 10 lines with no guard, the gate fails.

## The check

```bash
./scripts/run-hydra-gates.sh --scope-to-diff [--base origin/development] [app-dir]
# gate-50 line: [gate-50] security-config-fail-mode: PASS | FAIL — N unsafe config read(s)
```

Failures written to `/tmp/hydra-gate-security-config-fail-mode.log` in the shape `{file}:{line}: security-relevant config read of "{key}" has no fail-mode guard within 10 lines`.

## Fix guidance

Pick one, in preference order:

1. **Fail closed** (preferred for admin-triggered endpoints — the UI won't be able to reach the endpoint until configured anyway):

    ```php
    $listingRegister = $this->config->getValueString($this->appName, 'listing_register', '');
    if ($listingRegister === '') {
        return new JSONResponse(
            ['message' => $this->l10n->t('Listings feature is not configured')],
            Http::STATUS_SERVICE_UNAVAILABLE,
        );
    }
    ```

2. **Log-warn** (when the endpoint is genuinely optional — background job, non-admin cron):

    ```php
    if ($listingRegister === '' || $listingSchema === '') {
        $this->logger->warning('WOO-515 scope defense inactive: listing_register or listing_schema is empty');
    }
    ```

3. **Explicit guard before use**:

    ```php
    $registerScope = null;
    if ($listingRegister !== '') {
        $registerScope = $listingRegister;
    }
    // ... $registerScope is now typed nullable — downstream MUST handle null
    ```

Path 3 was what opencatalogi#86 did; it satisfies the gate's syntactic check but the reviewer can still note that the downstream service silently no-ops on null. Combine 3 + 2 (log-warn) for the tightest posture.

## Guardrails

- Never report a config read outside the PR diff as a violation — file selection is diff-scoped via `_in_scope`.
- Never flag a non-security key — the SEC_KEY regex uses word-boundary-anchored short tokens (`auth`, `rbac`, `permission`) so keys like `author_name` / `oauth_client_id` don't match.
- Never treat a `logger->info` / `logger->debug` as a fail-mode signal — only `warning`/`error`/`critical`/`alert` count.

## Related

- ADR-049 (config fail-mode for security-sensitive settings) — the ADR this gate operationalises.
- Gate-8 (`hydra-gate-unsafe-auth-resolver`) — the sibling gate for auth-resolver methods.
- Gate-47 (`hydra-gate-security-change-has-tests`) — the sibling gate on same PRs.
