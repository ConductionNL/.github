---
name: or-public-object-create-and-anon-ratelimit
description: "How to make an OpenRegister object publicly creatable (anonymous) with NC-native rate limiting + CORS, and the RBAC 'authenticated' PHP/SQL asymmetry"
metadata:
  node_type: memory
  type: reference
  originSessionId: 1b4e5f53-7e03-4596-aaad-102fec13aaa9
  hub: or-gotchas
  visibility: public
---

To let an anonymous browser (e.g. the conduction-website marketing forms) create
an OpenRegister object — the sanctioned pipelinq lead-intake path — four pieces:

1. **Schema RBAC grant.** `POST /apps/openregister/api/objects/{register}/{schema}`
   (`ObjectsController::create`) is already `@PublicPage @NoAdminRequired @NoCSRFRequired`.
   Anonymous create is denied by RBAC unless the schema's top-level
   `authorization` block **explicitly** grants the `public` group `create`
   (PermissionHandler fail-closed for anonymous writes). Shape:
   `"authorization": { "create": ["public","authenticated"], "read": ["authenticated"], "update": ["authenticated"], "delete": ["authenticated"] }`.
   ⚠️ Once a schema has ANY non-empty `authorization`, every action NOT listed is
   fail-closed DENIED (PermissionHandler.hasGroupPermission line ~1023) — so you
   MUST enumerate read/update/delete too or you break authenticated CRUD.

2. **The `authenticated` pseudo-group** = any logged-in user. The SQL layer
   (`MagicRbacHandler`) honoured it; the PHP layer (`PermissionHandler`) did NOT
   (single-object create/read/update/delete would wrongly deny non-admin staff).
   Fixed by calling `hasGroupPermission(groupId:'authenticated', userId:...)` in
   `evaluatePermission` after the admin check. `inheritFromPublic` defaults TRUE
   (`rbac.inherit_from_public_default`), so authenticated users also inherit any
   `public` grant.

3. **Rate limiting** = NC-native `#[AnonRateLimit(limit:30, period:60)]` attribute
   on `ObjectsController::create` (enforced by NC core RateLimitingMiddleware via
   `memcache.local` APCu; `ratelimit.protection.enabled` defaults on). OR's own
   `RateLimitMiddleware` deliberately SKIPS `@PublicPage`, so it does NOT cover
   this — the NC attribute is the mechanism. Applies to anonymous callers only.

4. **CORS** = new `Middleware/PublicApiCorsMiddleware` reflects the request Origin
   on `@PublicPage` responses (never allow-credentials). Browsers must send a
   CORS "simple request" (`application/x-www-form-urlencoded`) to skip the
   preflight OPTIONS the router has no route for.

Apply the schema change by bumping the register + schema `version` and calling
pipelinq `POST /api/settings/reimport` (force:true is safe — ImportHandler
`updateFromArray(id: existingId)` PRESERVES schema/object linkage). Verified live
2026-07-11: 201 + correct field mapping + CORS header present. See
[[website-forms-to-pipelinq-leads-2026-07-11]].

**Correction (14 Dec 2026, read in server core):** point 3's "Applies to anonymous callers only" is wrong. When a method has no `#[UserRateLimit]`, Nextcloud applies the `#[AnonRateLimit]` to signed-in users too, per remote address. Declare both. See [[anon-rate-limit-also-caps-signed-in-users]].
