# ADR-055: Authorization Gate Extensions — Create-Time Actors, Write Symmetry, Tenant Scope, RBAC Bypass Flags

## Status
Proposed

## Date
2026-07-07

## Context

The existing authorization gates (route-auth, no-admin-idor, semantic-auth,
orphan-auth, unsafe-auth-resolver) all reason about a caller acting on an
*existing object they can be checked against*. The 2026-07-07 fleet review
found five recurring authorization defect shapes that slip through that model:

1. **Create-time "on-behalf-of" (decidesk)**: `ProxyVoteController::register()`
   is `#[NoAdminRequired]` and accepts `grantorId`/`holderId` as body
   parameters — any authenticated user can register a proxy for arbitrary
   third parties. No object exists yet, so `no-admin-idor`'s
   fetch-object→compare-owner recipe has nothing to fetch. The same app's
   suspend/revoke path derives `$actor` correctly but uses it only as an audit
   label.
2. **Write-path asymmetry (opencatalogi)**: `ListingsController` hardens
   UPDATE with a field allow-list (`UPDATABLE_LISTING_FIELDS`) and gates
   `destroy()` admin-only as a "federation-topology change" — while `create()`
   passes the raw body through with no allow-list and no admin gate. Hardening
   one verb of a write surface while leaving its sibling on the default
   posture is a recurring reviewer blind spot.
3. **Spec-says-admin vs code-enforces-session (opencatalogi, larpingapp)**:
   spec text says "MUST allow an authenticated **admin**" (DIR-005) while the
   code checks only `getUser() !== null`; conversely a security tightening
   shipped without updating the spec scenario it invalidated (larpingapp
   PDF-062). Semantic-auth compares annotation to body, never to spec text.
4. **Missing tenant scope on `requireAction()`-guarded reads (scholiq)**: four
   controller methods rely solely on `ActionAuthService::requireAction()` — an
   instance-wide role check with no tenant concept — while sibling controllers
   hand-thread `tenant_id` into every filter. Cross-tenant IDOR recurs exactly
   where the shared auth primitive has no tenancy hook. hrmq independently hit
   the adjacent gap: no OR-native write-time validation attach point.
5. **Explicit RBAC bypass flags (softwarecatalog)**: `_rbac: false,
   _multitenancy: false` passed to OR's `ObjectService::find()` inside a
   user-facing flow let any authenticated user act on any contract UUID
   cross-organisation. The flags are legitimate for system/admin contexts and
   silently catastrophic elsewhere; nothing inventories their use.
6. **Gate gaming (launchpad, hermiq)**: attributes chosen to satisfy gate-5
   while the real check lives in the body (`#[NoAdminRequired]` + body
   `isAdmin()`, self-documented as a gate workaround), and semantic-auth's
   soft-fail letting a privileged marketplace `approve(force=true)` ship with
   no action-auth at all (hermiq v0.1.44).

## Decision

### 1. New gate: `foreign-actor-create`
A controller method that accepts an actor/subject identifier (`*Id` matching
user/member/grantor/holder/assignee/owner shapes) as a request parameter to a
mutating endpoint MUST validate it against the caller's identity or an explicit
role that permits acting on behalf of others. Absence of either → fail
(diff-scoped per ADR-020).

### 2. New gate: `write-path-symmetry`
If any mutating method on a controller applies a field allow-list or an
admin/role gate, every sibling mutating method on the same resource MUST apply
an equivalent guard or carry a reason-bearing exclusion
(`@write-symmetry exclude <reason>`).

### 3. Extend semantic-auth to spec text
When a changed controller method's `@spec` target contains "admin" in the
requirement's MUST-language, the method must carry an admin-implying posture
(no `NoAdminRequired`/`PublicPage`, or `AuthorizedAdminSetting`). Conversely, a
diff that tightens an authorization guard MUST touch the affected
`specs/**/spec.md` scenario in the same PR (warn).

### 4. Semantic-auth escalates to hard-fail for privileged mutations
A mutating endpoint whose body contains none of: per-object ownership check,
tenant scope, `requireAction()`/ActionAuth call, or admin check — while its
route is reachable by non-admins — is a hard fail, not a warn. The soft-fail
epoch ends with this ADR's acceptance.

### 5. Tenant scoping becomes a shared primitive
OpenRegister/AppHost grows a `TenantScopedObjectService` (wraps
`ObjectService::find`/`findAll`/`searchObjects`, auto-injects and verifies the
caller's `tenant_id`) so multi-tenant apps stop hand-threading tenant filters
per controller. Until it ships, multi-tenant apps MUST document per controller
why a `requireAction()`-only guard is tenant-safe. Companion OR ask: an
`x-openregister-validation` write-time hook (lifecycle fires only on named
transitions today), so schema-level compliance rules can block plain
create/update — the hrmq rule-engine gap.

### 6. New gate: `rbac-bypass-inventory`
Every `_rbac: false` or `_multitenancy: false` argument outside
`lib/Migration/`, `lib/Repair/`, `lib/BackgroundJob/`, or a method already
admin-gated MUST carry an adjacent justification comment
(`// rbac-bypass: <reason>`). Unannotated occurrences fail; annotated ones are
emitted as a report for periodic review.

## Consequences

- Confirmed instances already have per-app remediation changes from this
  review round: decidesk `board-proxy-vote-authorization-guard`, opencatalogi
  `harden-listings-admin-write-surface`, scholiq
  `fix-cross-tenant-idor-planid-lookups`, softwarecatalog
  `contract-approval-ownership-guard`, hermiq
  `fix-skill-marketplace-action-auth`, launchpad
  `fix-group-dashboard-admin-auth-attribute`.
- Rule 4 will surface latent misses fleet-wide on first run; per ADR-020 the
  gate is diff-scoped, so legacy debt surfaces only when touched.
- The `TenantScopedObjectService` and `x-openregister-validation` asks are
  OpenRegister-side follow-ups; this ADR fixes the policy, their specs live
  with OR.
