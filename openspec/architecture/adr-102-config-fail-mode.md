# ADR-102 — Security-relevant config keys must declare a fail-mode

> **Renumbered ADR-049 → ADR-102 on 2026-08-26.** `ADR-049` was claimed by two
> documents at once. It stays with [Declarative Widget Vocabulary](adr-049-declarative-widget-vocabulary.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-049"; this document moved to the
> next free number. Existing citations reading "ADR-049" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

## Status

Accepted

## Date

2026-07-03

## Context

Nextcloud config values default to `''` (or the caller-supplied default) when unset. For most keys — theme name, feature flag, i18n locale — an empty default is a safe fallback. For **security-relevant keys**, empty means "no scope applied", which is functionally identical to disabling the defense.

Reference case: opencatalogi PR #86 (WOO-515, DELETE scope). The controller reads `listing_register` and `listing_schema` via `$this->config->getValueString('opencatalogi', 'listing_register', '')` and passes both to OpenRegister's `ObjectService::deleteObject()`. But OR only activates scope enforcement when both are non-null (`$hasScope = ($register !== null && $schema !== null)`, `ObjectService.php:1685`). Result: on an unconfigured or half-configured install, the WOO-515 defense **silently turns off** with no log entry — the failure mode the PR was written to prevent.

The pattern is not unique to opencatalogi. Every app that reads a security-scoping config key (allowlist, allow_list, register/schema ID, RBAC scope, CSRF setting, trusted origins) has the same failure mode if it does not decide, in code, what to do on empty.

## Decision

Any read of a security-relevant config key — via `IAppConfig::getValueString/getValueBool/getValueInt`, or `IConfig::getAppValue*` — must handle the empty-default explicitly within 10 lines of the read. Acceptable handlers, in preference order:

1. **Fail closed** — early return / throw with an HTTP status ≥ 500 (or a domain exception that maps to one via ADR-051).

    ```php
    $listingRegister = $this->config->getValueString($this->appName, 'listing_register', '');
    if ($listingRegister === '') {
        return new JSONResponse(
            ['message' => $this->l10n->t('Listings feature is not configured'), 'error' => 'not-configured'],
            Http::STATUS_SERVICE_UNAVAILABLE,
        );
    }
    ```

    **Status code choice:** `503 Service Unavailable` communicates a transient outage and — per RFC 9110 §15.6.4 — SHOULD be paired with a `Retry-After` header if the client is expected to retry. Many clients and reverse proxies retry 503 by default. For a *permanent* config-absence case (feature not installed, config key never provisioned), `412 Precondition Failed` or `501 Not Implemented` is more semantically precise and less likely to trigger unwanted retry loops. Reserve 503 for cases where the missing config is expected to be restored (e.g. mid-deploy, secret-rotation gap).

2. **Log-warn** — for background jobs and non-admin cron paths where blocking would break scheduling:

    ```php
    if ($listingRegister === '' || $listingSchema === '') {
        $this->logger->warning('WOO-515 scope defense inactive: listing_register or listing_schema is empty');
    }
    ```

3. **Explicit non-empty guard** — for downstream sites where null is a valid input; forces the developer to think about the null branch:

    ```php
    $registerScope = null;
    if ($listingRegister !== '') {
        $registerScope = $listingRegister;
    }
    // downstream MUST handle null explicitly
    ```

    Combine with (2) log-warn for the tightest posture.

### Security-relevant key predicate

A config key is security-relevant when its name matches any of:

- Scope IDs: `*register*`, `*schema*`, `*_scope`, `*_id_scope`
- Allow/block lists: `*allowed_*`, `*allow_list*`, `*whitelist*`, `*blocklist*`
- Auth/permission: `*csrf*`, `*rbac*`, `*permission*`, `*auth*`
- Secrets: `*_secret*`, `*_key*`, `*_token*`
- Federation/trust: `instance_aliases`, `trusted_domains`, `trusted_proxies`

The predicate is loose on purpose — a false-positive on a non-security key means one extra guard clause; a false-negative on a security key means a silently-broken defense.

### Non-goals

- The ADR does not require app-config keys to have a schema. Individual apps may adopt schemas separately.
- The ADR does not require admin-UI validation on write. That is a nice-to-have; the fail-mode on read is the hard rule.

### Enforcement

`hydra-gate-security-config-fail-mode` (gate-50) — mechanical enforcement. Scans changed controllers/services for security-relevant `getValueString/getValueBool/getValueInt` reads; requires a fail-mode signal (early-return, throw, logger-warn, or non-empty guard) within 10 lines. Diff-scoped per ADR-020.

## Consequences

- Security-scoping features stop silently no-op'ing on unconfigured installs.
- New controllers reading security config carry an explicit fail-mode block. Cost: 3–5 lines of guard. Benefit: no more "the defense is off but nobody knows".
- Reviewers get a mechanical signal on the class of bug that took three rounds to catch on opencatalogi#86.

## Related

- ADR-005 (security) — the ADR this extends.
- ADR-051 (controller exception translation) — the error-response shape used by fail-closed handlers.
- Gate-33 (`hydra-gate-security-config-fail-mode`) — mechanical enforcement.
- opencatalogi PR #86 review — the diagnostic case.
