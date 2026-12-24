---
name: nc-security-defaults
description: Nextcloud SecurityMiddleware default behavior — controllers without @NoAdminRequired ARE admin-only. Common wave-3 agent false-positive.
metadata:
  node_type: memory
  type: reference
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Nextcloud's `SecurityMiddleware` (NC `server/lib/private/AppFramework/Middleware/Security/SecurityMiddleware.php:168-172`) DEFAULTS to **admin-only** for any `Controller` action that lacks `@NoAdminRequired`. Throws `NotAdminException` otherwise.

**Implications for code review:**
- A controller method without `@NoAdminRequired` is admin-only EVEN IF no explicit `#[AuthorizedAdminSetting]` attribute is present.
- A comment claiming `#[AuthorizedAdminSetting]` is applied (but the attribute is missing) is doc rot, NOT a security hole.
- The framework default IS the security boundary.

`@PublicPage` = anonymous OK. `@NoAdminRequired` = any authed user OK. Absence of both = admin-only.

**Wave-3 false-positives this catches:**
- nctemplate TC1 (2026-05-28): agent claimed MetricsController was "not admin-gated" because the comment cited a non-applied attribute. Verification showed the framework default already enforces admin-only.
- Any similar "missing admin attribute" claim should be checked against NC's middleware defaults before being treated as REAL.

**Related catches in wave-3 verification:**
- `::class` resolution: PHP `Foo::class` resolves to a string at compile-time and does NOT trigger autoload. Agents claiming "registering a listener for `SomeEvent::class` autoloads SomeEvent" are wrong (verified via `php -r`).
- `simplexml_load_string` on PHP 8 + libxml ≥2.9 default-disables external entity loading. Standalone calls are safe-by-default; XXE is only a real concern if a permissive entity loader is leaked process-wide.
- Guzzle `verify:true` and `allow_redirects:true` are the **safe** defaults. Agents claiming "TLS off" or "redirects enabled" should be verified by checking what's actually configured — often the agent saw a peer service with explicit safer overrides and wrongly inferred the un-overridden one was unsafe.

See [[or-objectservice-api]] for the same caveat applied to OR-API claims.
