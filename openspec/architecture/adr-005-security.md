- Auth: Nextcloud built-in ONLY. NO custom login, sessions, tokens, password storage.
- Admin check: `IGroupManager::isAdmin()` on BACKEND. Frontend-only checks = vulnerability.
- Per-object authorization (IDOR prevention): every mutation endpoint that operates on a specific
  object MUST check that the authenticated user owns, is in the group of, or is admin for THAT
  object — not just that they are logged in. `#[NoAdminRequired]` opens the endpoint to all users;
  without a per-object check, any user can modify any object by guessing its ID.
  Pattern: fetch object → extract `assigneeUserId`/`assigneeGroupId`/`createdBy` → check
  (owner OR in group OR admin) → throw `OCSForbiddenException` if none apply. Extract into a
  reusable `authorizeXxx(object, user)` service method, called from every PUT/POST/DELETE.
- Multi-tenant isolation: enforce at API/service level, not UI only.
- NO PII in logs, error responses, or debug output.
- Audit trails: use `$user->getUID()` — NEVER `$user->getDisplayName()` (mutable, spoofable).
- Identity: always derive from `IUserSession` on backend — NEVER trust frontend-sent user IDs or display names.
- Nextcloud endpoint defaults: NO annotation = admin-only. Non-admin endpoints (agent/staff actions)
  MUST have `#[NoAdminRequired]` attribute. Pair every `#[NoAdminRequired]` with a per-object auth
  check — never trust the session alone for mutation.
- **Auth attribute must match the method's actual requirement** (semantic consistency, not just
  syntactic presence — observed 2026-04-23 on decidesk#44 where the builder satisfied the route-
  auth gate by adding `#[NoAdminRequired]` to a method whose body calls `requireAdmin()`):
  - `#[PublicPage]` — genuinely public; body MUST NOT call `requireAdmin()`, `isAdmin()`, or
    return `Http::STATUS_UNAUTHORIZED/FORBIDDEN` conditionally. Use for login pages, OAuth
    callbacks, public manifests.
  - `#[NoAdminRequired]` — any authenticated user allowed; body MUST carry a per-object auth
    check (ADR-005 Rule 3 / `hydra-gate-no-admin-idor`). Body MUST NOT call `requireAdmin()` —
    that semantics belongs on `#[AuthorizedAdminSetting]` instead.
  - `#[AuthorizedAdminSetting(Application::APP_ID)]` — admin-only, framework-enforced at the
    middleware layer. Preferred for methods that call `requireAdmin()` / `isAdmin()` in body;
    lifts the check out of the controller into the routing table where it is declarative
    and grep-able. Two equivalent constructor forms — positional
    `#[AuthorizedAdminSetting(Application::APP_ID)]` (all NC versions) and the named-arg
    form `#[AuthorizedAdminSetting(settings: <AdminSettingsClass>::class)]` (NC 29+
    preferred, ties the attribute to the concrete `IAdminSettings` implementation and
    surfaces the section title in the admin UI). Both remain valid; prefer named-arg on
    NC 29+ codebases.
  - No annotation — admin-only by Nextcloud default; prefer the explicit
    `#[AuthorizedAdminSetting]` for clarity.
  Enforcement: `hydra-gate-semantic-auth` (gate-9) catches common mismatches (`NoAdminRequired`
  + `requireAdmin()` body, `PublicPage` + body auth check). Gate-5 remains syntactic-only
  (attribute present); gate-9 is the semantic layer.
- **Admin-surface CRUD endpoints use `#[AuthorizedAdminSetting]`, not `#[NoAdminRequired]`**
  (extends the semantic-auth rule above; gate-7 `hydra-gate-no-admin-idor` catches the
  per-object IDOR variant, this rule covers whole-surface admin CRUD which gate-7 does not
  reach). A controller method that mutates instance-wide administrative state (federation
  peers, publication catalogs, register/schema definitions, app-level configuration) is not
  merely "authenticated user allowed" — it is *admin-only*. `#[NoAdminRequired]` on such
  methods opens the instance-wide surface to any authed user. For whole-surface CRUD, the
  correct annotation is `#[AuthorizedAdminSetting(settings: <AdminSettingsClass>::class)]`
  — framework-enforced at the middleware layer, no ambiguity. Reference case: opencatalogi
  PR #79 F1/F2 — `ListingsController::destroy()` and `::update()` shipped with
  `#[NoAdminRequired]` on an admin-configuration surface.
- **`@NoCSRFRequired` co-change rule: dropping the annotation requires updating frontend
  callers in the same PR.** `@NoCSRFRequired` is a deliberate escape hatch (federation
  gossip endpoints, unauthenticated OAuth callbacks). When a security-hardening PR removes
  it, the endpoint immediately begins rejecting callers that lack a CSRF-satisfying signal
  (`requesttoken` header via `@nextcloud/auth`, or `OCS-APIRequest: true` header). Frontend
  callers using raw `fetch()` with neither signal will silently 412 on the first hit. Every
  PR that removes `@NoCSRFRequired` from a controller method MUST touch the corresponding
  frontend callers in the same diff — either by switching to `@nextcloud/axios` (auto-injects
  `requesttoken`) or by adding `OCS-APIRequest: true` to the request headers. Enforcement:
  `hydra-gate-csrf-cochange` (gate-48). Reference case: opencatalogi PR #79 F1/F2/F8 —
  `@NoCSRFRequired` retained even after the admin guard tightened, leaving a silent-break
  vulnerability window.
- Input validation: all user-supplied strings that flow into URLs (query params, path segments)
  MUST be URL-encoded (`encodeURIComponent` in Vue/JS, `rawurlencode` in PHP). Email Message-IDs,
  file names, and free-text fields commonly contain `<`, `>`, `/`, `@`, `&` which break unencoded.
- File uploads: validate type + size before storage.
- API responses: NO stack traces, SQL, or internal paths.
- Error messages: use static, generic messages (`'Operation failed'`, `'Not authorized'`) — NEVER
  return `$e->getMessage()` to clients. Log the real error server-side with `$this->logger->error()`.
- Test collections: NEVER commit default credentials — use env variable placeholders.
