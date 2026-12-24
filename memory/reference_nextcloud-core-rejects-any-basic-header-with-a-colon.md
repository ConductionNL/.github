---
name: nextcloud-core-rejects-any-basic-header-with-a-colon
description: "Nextcloud core base64-decodes every Authorization: Basic header before routing; if it contains a colon it tries a login and answers 401 for any app route, so external Basic tokens (cmi5) must be wrapped"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found 2026-10-04 on learniq's cmi5 LRS (server stable35):
- `lib/OC.php:1337-1345` (`handleAuthHeaders`) decodes any Basic header; if the decoded text has a `:` it is split into user/password and `tryBasicAuthLogin` runs. On failure `index.php:57-68` returns `401 {"message":""}` before routing, for every app route including `#[PublicPage]` and OCS. The only exempt path is `/apps/oauth2/api/v1/token` (`lib/OC.php:1188`).
- Each such request counts as a failed login for the caller IP, so a whole school behind one IP can get brute-force throttled.
- learniq's cmi5 auth-token was a bare RS256 JWT; its header decodes to `{"alg":"RS256",...}`, which contains a colon, so every AU statement was rejected.

Fix learniq #1444: the auth-token is `base64(JWT)` (decoded value has no colon); `LrsController` unwraps it via `Cmi5LaunchTokenService::verifyAuthToken()`. Opaque to the AU, so still cmi5-conformant. Rejected alternative: a technical NC user with an app password per launch.

**How to apply:** any app endpoint receiving Basic auth from an external client hits this; make sure the decoded credential cannot contain a colon, or use another header.
