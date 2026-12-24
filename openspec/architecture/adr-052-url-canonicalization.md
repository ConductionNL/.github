# ADR-052 — URL comparison uses a shared canonicalizer utility

## Status

Accepted

## Date

2026-07-03

## Context

Multiple Conduction apps compare URLs to decide identity: self-detection (federation gossip), allowlists (trusted domains, instance aliases), duplicate-listing avoidance, and OIDC/OAuth callback validation. Each of these has independently reinvented URL parsing with `parse_url()` + manual string comparison, and each has independently hit the same three classes of bug:

- **Default ports** — `parse_url()` returns `null` for the port when the URL omits it (never `80` or `443`). Comparing `parse_url('https://example.com')['port']` (null) against `parse_url('https://example.com:443')['port']` (443) yields false. Legitimate self-URLs slip through.
- **Case sensitivity** — RFC 3986 says host is case-insensitive; comparing raw `parse_url()` output makes `Example.com` and `example.com` fail to match.
- **IPv6 brackets** — `explode(':', $alias, 2)` is a common shortcut for `host:port` splitting. On `[::1]:8080` it yields `['[', ':1]:8080']` — silently broken.

Reference case: opencatalogi PR #85 (WOO-516) — the `isSelfInstance()` helper compares peers by host+port but fails on all three classes above; the exact scenario the PR was written to fix (`http://nc-fed-1/directory` matched against `nc-fed-1:80` in `instance_aliases`) still doesn't match under the delivered implementation.

Every future feature that compares URLs will hit these bugs unless they share one implementation.

## Decision

Every URL comparison in a Conduction app uses a shared canonicalizer utility. Apps that need URL identity checks (self-detection, allowlist, OAuth redirect validation, dedup) MUST import this utility instead of writing their own `parse_url()` + comparison.

### Utility contract

```php
namespace OCA\<AppId>\Utility;

class UrlCanonicalizer
{
    /**
     * Normalize a URL for equality comparison.
     *
     * Applies: lowercase scheme, lowercase host, IPv6 bracket preservation,
     * default-port normalisation (http→80, https→443), trailing-slash strip.
     *
     * @param string $url
     * @return array{scheme: ?string, host: ?string, port: ?int, path: string}
     * @throws \InvalidArgumentException on malformed input
     */
    public static function parse(string $url): array;

    /**
     * True iff two URLs refer to the same host+port under canonicalisation.
     *
     * Scheme-mismatch policy: by default http:// and https:// are considered
     * different identities. Pass $ignoreScheme=true to collapse them (useful
     * behind reverse proxies).
     *
     * @param string $a
     * @param string $b
     * @param bool $ignoreScheme
     * @return bool
     */
    public static function sameHostPort(string $a, string $b, bool $ignoreScheme=false): bool;

    /**
     * Parse a host:port alias string (used by config allowlists) into
     * (host, port). Handles bracketed IPv6 literals ([::1]:8080). Returns
     * null port when the alias omits it.
     *
     * @param string $alias
     * @return array{host: string, port: ?int}
     * @throws \InvalidArgumentException on malformed input
     */
    public static function parseAlias(string $alias): array;
}
```

### Canonicalization rules

- **Scheme** — lowercased. `HTTP` → `http`. Non-http(s) schemes are preserved but not equated to any http variant.
- **Host** — lowercased (RFC 3986 §3.2.2). IPv6 literals preserved with square brackets in the canonical form; internal comparison strips brackets.
- **Port** — explicit ports respected; empty ports substituted with the scheme default (`http`→80, `https`→443). For non-http(s) schemes, the port defaults to `null`.
- **Path** — trailing `/` stripped except for the root path (`/`).
- **Query, fragment, userinfo** — dropped from the canonical form for identity comparison. Callers that need query-string identity build their own predicate on top.

### Non-goals

- The utility does NOT do DNS resolution. `example.com` and `www.example.com` are considered different identities. Reverse-proxy aliases go through the app-config allowlist (`instance_aliases` and friends), not DNS.
- The utility does NOT canonicalise IDN (punycode ↔ Unicode). Apps that need IDN parity can layer on top; the base contract stays simple.

### Location

Each app owns its own `UrlCanonicalizer` implementation to avoid a hard cross-app dependency, but the API is identical across apps (this ADR is the contract). Future work may consolidate into `@nextcloud/php-uri-utils` or an OpenRegister service.

### Enforcement (deferred)

A future gate (`hydra-gate-inline-url-parsing`) may flag inline `parse_url()` + manual comparison patterns in changed files and require using the utility. Not landed in this ADR's initial batch — first three adopters (opencatalogi, decidesk, docudesk) validate the API shape before the gate ships.

## Consequences

- Every future SSRF-adjacent feature (self-detection, allowlist, callback validation) uses the same canonicalizer; every future URL bug is fixed once.
- Existing inline URL comparisons migrate opportunistically (next touch); no big-bang refactor.
- Tests live alongside the utility (`tests/Utility/UrlCanonicalizerTest.php`) — table-driven, one row per edge case. This is the "reference test suite" for URL identity.

## Related

- ADR-005 (security) — SSRF context.
- ADR-049 (config fail-mode) — sibling ADR on security-relevant config.
- opencatalogi PR #85 review — the diagnostic case.
