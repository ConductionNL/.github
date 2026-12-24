---
name: anon-rate-limit-also-caps-signed-in-users
description: "Nextcloud applies #[AnonRateLimit] to signed-in users too when the method has no #[UserRateLimit], so a limit meant for anonymous callers stopped editors with a 429 after 30 file uploads"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: f237dab1-dc9e-4d4e-a88a-71e8dbc31bf6.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

Server core, `RateLimitingMiddleware::beforeController()`: for a signed-in user it looks for `UserRateLimit` first. If the method has none, it falls through to `AnonRateLimit`, with the source comment "If not user specific rate limit is found the Anon rate limit applies!". That fallback counts per remote address, so colleagues behind one IP share the quota. Read in the local server checkout on 14 Dec 2026.

What it cost: a tester uploading 91 documents to a publication got a 429 after 30, and again at 60 on retry (opencatalogi#3210). ADR-082 had asked for a rate limit on public endpoints and only the anonymous one was declared. Fixed in openregister#11359 (backport #11360).

**How to avoid it:** an endpoint that serves both anonymous and signed-in callers needs an explicit `#[UserRateLimit]` beside `#[AnonRateLimit]`, sized for bulk work. Test it signed in, with more calls than the anonymous limit.

Related: [[or-public-object-create-and-anon-ratelimit]], [[portaliq-anon-rate-limit-empties-signed-in-blocks]], [[throttle-measured-at-wrong-layer]]
