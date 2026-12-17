# ADR-040: AppHost — Declarative Observability + Boilerplate Offload

## Status
Proposed

## Date
2026-06-16

## Context

Every Conduction NC app hard-requires OpenRegister (ADR-022) and re-implements
the same plumbing on top of it. A 2026-06 fleet audit measured the duplication
concretely:

- **Health + metrics endpoints.** 14 of 17 apps ship a hand-written
  `HealthController` and 11 of 17 a hand-written `MetricsController`. The
  bodies are near-byte-identical: `SELECT 1` for the database probe, a temp
  file write+unlink for the filesystem probe, an `IAppManager::isEnabledForUser`
  check for OpenRegister, a `# HELP`/`# TYPE` Prometheus text render with the
  `{app}_` prefix. Where they differ, they differ *wrongly* — openbuild
  auth-gated its `/api/health` (ADR-006 says health is public), nldesign made
  `/api/metrics` public (ADR-006 says metrics are admin-only), shillinq emits
  metrics as JSON instead of Prometheus 0.0.4. Each app re-derived the contract
  and a third of them drifted.
- **Boilerplate controllers + DI.** Dashboard / Preferences / Settings page
  controllers, the `Application::register()` DI wiring, and the standard
  `appinfo/routes.php` skeleton are copied per app. decidesk registers 89
  services across 1,295 LOC of `Application.php`; softwarecatalog 45+; shillinq
  and pipelinq comparable. Most of those registrations are the same shapes.
- **CRUD passthrough.** opencatalogi, openconnector, zaakafhandelapp and
  launchpad still ship thin controller/service methods that forward a request
  to OpenRegister's `ObjectService` — the exact dead-code shape ADR-022 and
  gate-17 (redundant-controller) already flag, but which keeps reappearing
  because there is no shared host that owns the HTTP→ObjectService wrapper.

OpenRegister is already the foundation that owns the *abstractions* apps
consume (ADR-022). What it does not yet own is the **host runtime** that turns a
declared intent into the byte-identical controller body every app currently
hand-writes. ADR-006 says *what* the health/metrics contract is; nobody owns
*the one implementation* of it.

The fix is an OR-owned **AppHost**: a declarative observability engine plus a
boilerplate-offload harness plus the "declarative app" end-state those two
unlock. AppHost is the host-runtime dual of ADR-022 (consume OR abstractions)
and the runtime that makes ADR-006 (metrics/health contract) and ADR-031
(declare behaviour, don't class-encode it) true *by construction* rather than
by per-app discipline.

This ADR **specialises ADR-006** (it owns the single implementation of the
health/metrics contract ADR-006 specifies) and **specialises ADR-022** (it adds
a host-runtime abstraction class to the consume-OR-abstractions principle),
exactly as ADR-035 specialises ADR-022 for the MCP-discovery abstraction.

## Decision

### 1. AppHost is one OR-owned engine spanning observability, boilerplate, and the declarative-app end-state

The AppHost is a set of classes under `OCA\OpenRegister\AppHost\`, shipped and
versioned by OpenRegister, covering three layers:

**(a) Declarative observability engine.** A manifest `observability` block
(`src/manifest.json`, parsed by `ManifestService`) declares health checks and
metrics; OR-owned generic controllers render them.

- `observability.health.checks[]` draws from a **closed set of 5 check types**:
  `database`, `filesystem`, `appEnabled`, `appConfig`, `orAvailable`. Each
  check carries a `severity` of `critical` (default — failure drives status
  `error`) or `degraded` (failure drives status `degraded`, endpoint still
  returns success). The response shape is
  `{ "status": "ok|degraded|error", "app", "version", "checks": { "<id>": "ok|failed: ..." } }`.
- `observability.metrics[]` draws from a **closed set of 6 source kinds**:
  `objectCount`, `objectSum`, `tableCount`, `appConfig`, `provider`, plus the
  two **implicit** metrics `{app}_info` and `{app}_up` that every app emits and
  no app declares.
- `GenericHealthController` MUST be annotated `#[PublicPage]` +
  `#[NoCSRFRequired]` (ADR-006: health is public). `GenericMetricsController`
  MUST be admin-only (no `#[NoAdminRequired]`) and MUST render Prometheus text
  exposition format **0.0.4** with `# HELP`/`# TYPE` lines and the `{app}_`
  prefix (sanitised to `[a-z_]`). Auth posture and exposition format are
  **engine-owned**; leaf apps cannot drift them.

**(b) Boilerplate controllers + bootstrap harness.** OR ships generic
Dashboard / Preferences / Settings page controllers and a registration helper:

- `AppHost\Bootstrap::register($context, $appId, $options)` performs the
  standard DI wiring (generic controller aliases bound to the calling app's id,
  ManifestService path, ObjectService resolution) that every `Application.php`
  copies today.
- `AppHost\Routes::standard($extra)` returns the standard
  `appinfo/routes.php` route set (health, metrics, the page controllers) with
  `$extra` merged for app-specific routes.

**(c) The "declarative app" end-state.** Together, (a) and (b) let a new app
declare its observability and its standard pages in `src/manifest.json` +
a one-line `Bootstrap::register()` call, shipping zero hand-written
health/metrics/page controller bodies.

All three layers live in `OCA\OpenRegister\AppHost\`. Generic controllers
receive the calling app's id via the alias registration set in the leaf app's
`Application.php` (the `Bootstrap::register()` helper), and load the manifest
through the existing `ManifestService` path used by `GET /api/manifest/{appId}`.

### 2. Adoption is opt-in, with a soft non-blocking new-app reviewer flag

The engine is **available to every app** but **mandatory for none**. There is
no hard gate.

- **New apps** SHOULD adopt AppHost. A Hydra reviewer pass on a new-app PR that
  ships a hand-written `HealthController`/`MetricsController` instead of the
  AppHost `observability` block emits a **soft, non-blocking advisory** — the
  same posture ADR-035 uses for MCP coverage. The advisory does NOT set
  `code-review:requires-changes`, does NOT block merge, and does NOT consume a
  reviewer turn budget beyond a single check.
- **Existing apps** migrate **incrementally** via chained per-app
  `adopt-apphost` openspec changes (one per app, each `depends_on` the engine
  spec). There is no big-bang rollout and no deadline.

Adoption is a deliberate, recorded decision — not a hard requirement.

### 3. `tableCount` is allowed, allowlist-constrained, and aggregate-only

The `tableCount` metric source MAY name any `oc_` table. This is **not** a
privilege escalation: the manifest ships inside the app package at the same
trust level as the PHP it replaces. It is constrained as follows:

- The engine emits **aggregate counts only** (`COUNT` / `SUM` via QueryBuilder
  `GROUP BY`) — **never row data**. No column value other than a `groupBy`
  label ever leaves the engine.
- `tableCount.table` MUST match the allowlist regex `/^[a-z0-9_]+$/` and MUST be
  passed through the QueryBuilder table API — never string-concatenated into
  SQL.
- The trust statement is explicit: AppHost takes on **the same trust as the PHP
  it replaces**, no more. A hand-written metrics controller could already query
  any table; the engine narrows that to aggregate-only behind a regex.

### 4. Per-app observability URLs are ratified; OR-central URLs are rejected

Health and metrics are served at the **per-app** paths
`/apps/{appid}/api/health` and `/apps/{appid}/api/metrics`. OR-central routing
(`/apps/openregister/api/apps/{appId}/health`) is **rejected**: it would force
fleet-wide reconfiguration of existing Prometheus scrape configs and Kubernetes
probes for zero benefit. Existing scrape configs and probes keep working
unchanged after adoption.

### 5. ADR-006 now permits a declared per-app `statusCodePolicy` override

The health `statusCodePolicy` is a **per-app** declarative setting, not a global
constant:

- `"adr006"` (default): HTTP **503** when any `critical` check fails, HTTP
  **200** with `status=degraded` otherwise.
- `"always200"`: always HTTP **200**, with the `status` field carrying
  `ok`/`degraded`/`error`. This sanctions Decidiq's reverse-proxy probe
  contract (decidesk REQ-API-004), which legitimately requires a constant 200.

ADR-006 is hereby amended to **permit this declared per-app override**. An app
that needs `always200` declares it; everyone else gets ADR-006's 503 behaviour
by default.

### 6. The descriptor sets are closed; new kinds land only via an ADR-040 amendment

The 5 health-check types and 6 metric source kinds are a **closed set**. The
engine MUST NOT special-case an individual app. Anything a descriptor cannot
express goes through the `provider` escape hatch (the app's registered
`IMetricsProvider`, executing app-owned PHP at the same trust as today's
hand-written controller). If a *third* app needs the same provider logic, that
is the signal to promote it to a **new descriptor kind via an amendment to this
ADR** — never by branching the engine on an app id.

### 7. AppHost specialises ADR-006 and ADR-022

AppHost is positioned as the host-runtime specialisation of two existing ADRs,
the way ADR-035 specialises ADR-022:

- **Specialises ADR-006** — it owns the single canonical implementation of the
  health/metrics contract ADR-006 specifies, and amends ADR-006 to permit the
  per-app `statusCodePolicy` override (Decision 5).
- **Specialises ADR-022** — it adds a *host-runtime* abstraction class to the
  "apps consume OR abstractions" principle: apps consume the AppHost engine
  rather than re-implementing health/metrics/boilerplate per app.

### 8. The OR-served shell bundle is deferred

A future AppHost layer would have OR serve the app shell bundle directly. That
layer is **deferred** — it is blocked on `@conduction/nextcloud-vue` publishing
the shell as a consumable artefact. This ADR does not decide it; it records the
dependency so a later ADR-040 amendment can pick it up once the shell ships.

## Consequences

### Positive

- **One implementation of the ADR-006 contract.** Health/metrics auth posture
  and exposition format are engine-owned; the openbuild (auth-gated health),
  nldesign (public metrics) and shillinq (JSON-not-Prometheus) violations are
  fixed centrally on adoption rather than chased per app.
- **A large LOC prize at near-zero risk for Tier 1.** ~4K LOC of byte-identical
  health/metrics bodies collapse to declarations.
- **Drift becomes impossible, not just discouraged.** A declared check cannot
  silently gate health behind auth or emit JSON metrics; the engine owns those.
- **New abstraction class, same governance.** AppHost lands under
  `OCA\OpenRegister\AppHost\` via OR's own openspec process and updates ADR-022's
  abstraction list, exactly as other OR abstractions do.
- **Closed descriptor sets keep the engine honest.** No app-specific branches;
  growth is deliberate and ADR-reviewed.

### Negative

- **Indirection.** A reader of a leaf app no longer sees the health body inline;
  they see a declaration and must know the engine renders it. Mitigated by the
  closed, documented descriptor sets and the per-app URLs staying identical.
- **OR becomes the host for one more capability.** A bug in the engine touches
  every adopted app. Mitigated by the engine being thin (HTTP→ObjectService
  wrapper + NC plumbing only) and by the aggregate-only `tableCount` constraint.
- **Tier 2/3 wins are smaller per LOC.** In big apps the boilerplate/CRUD
  offload is less about raw LOC and more about consistency + eliminating a whole
  bug class (drifted contracts, phantom passthrough); the headline LOC number
  is a Tier 1 phenomenon.
- **Provider escape hatch can hide growth.** A second `provider` doing the same
  thing is a smell; the amendment discipline (Decision 6) is the control.

### Migration

- **The ADR text ships via this change** (`adr-040-declarative-observability`),
  markdown only, no code.
- **The engine ships in OpenRegister** via the chained changes
  `apphost-observability-engine` and `apphost-boilerplate-controllers` (both
  `depends_on` this ADR's change slug `adr-040-declarative-observability`), then
  `openregister-adopt-apphost` (dogfood) `depends_on` both engine changes.
- **Default behaviour when the `observability` block is absent:** health =
  `database` + (`orAvailable` if the app's manifest declares OR registers);
  metrics = implicit `{app}_info`/`{app}_up` only. This is how
  larpingapp/softwarecatalog/zaakafhandelapp/openbuild get compliant endpoints
  with zero descriptors.
- **Existing apps** migrate via one chained `adopt-apphost` change each, on each
  app's own schedule. No deadline, no big-bang.
- **Rollback:** `git revert` removes the ADR + change. The engine is additive;
  apps that have not adopted it are unaffected.

## Related

- **[adr-006-metrics.md](adr-006-metrics.md)** — the health/metrics contract
  this ADR owns the single implementation of, and amends to permit the per-app
  `statusCodePolicy` override (Decision 5).
- **[adr-022-apps-consume-or-abstractions.md](adr-022-apps-consume-or-abstractions.md)** —
  AppHost adds a host-runtime abstraction class to this principle; this ADR
  specialises it the way ADR-035 does for MCP discovery.
- **[adr-024-app-manifest.md](adr-024-app-manifest.md)** — the manifest this
  ADR's `observability` block extends; parsed by the same `ManifestService`.
- **[adr-031-schema-declarative-business-logic.md](adr-031-schema-declarative-business-logic.md)** —
  "declare behaviour, don't class-encode it"; the observability block is the
  same idea applied to health/metrics.
- **[adr-032-spec-sizing-and-chaining.md](adr-032-spec-sizing-and-chaining.md)** —
  the `depends_on` chain this ADR's engine changes follow (config → code →
  dogfood).
- **[adr-035-mcp-per-app-coverage.md](adr-035-mcp-per-app-coverage.md)** — the
  opt-in + soft-reviewer-flag adoption posture Decision 2 mirrors.
- **Source change**: `hydra/openspec/changes/adr-040-declarative-observability/`.
