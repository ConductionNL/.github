# ADR-042: App First-Time Setup Wizard

## Status
Proposed

## Date
2026-06-22

## Context

Conduction apps need configuration + seed data before they are usable, and there
is no shared way to drive or check that:

- **Setup rides on install-time repair steps that silently skip.** A repair step
  guarded by `isOpenRegisterAvailable()` (which uses `isEnabledForUser`, false in
  session-less CLI/repair contexts) returns early — procest's bezwaar/beroep
  caseTypes never seeded on the CLI/automated install for exactly this reason.
  Repair steps also only re-run on version bump, so existing instances stay
  unseeded with no remedy.
- **The browser cannot seed.** OpenRegister enforces RBAC on `saveObject`; a
  normal user/admin clicking a "seed" button in the UI gets *"User 'Anonymous'
  does not have permission to 'create' objects in schema 'Case Type'"*. Web-UI
  installs happen to work (admin request context); CLI/automated installs do not.
- **Per-app one-offs.** procest ships `TenantOnboardingDashboard`, launchpad ships
  a hard-coded `SetupWizardModal`. Each app re-derives the flow, the gating and
  the "is this configured?" check.
- **Required pre-conditions vary and matter.** shillinq must not seed any
  tenant-keyed data until an Administration + legal region + RGS template are
  chosen (hard "C2" constraint); pipelinq needs a reporting currency before
  commercial widgets render; procest needs an initialised register. These are
  real "the app is broken until you pick this" gates.

The building blocks already exist in `@conduction/nextcloud-vue`: `CnWizardDialog`
(multi-step modal engine), `CnAdminSettingsShell` (abstract admin chrome),
`CnSuggestFeatureModal` + `CnActionsMenu` (the "help us" modal), `fieldsFromSchema`
(schema→form fields), `CnAppRoot`'s phased boot (loading → dependency-check →
shell), and the v2 manifest's `dependencies[]` + `observability.health.checks[]`.
What is missing is a shared *contract* that turns a declared setup intent into a
gating wizard plus a privileged server-side action to run it.

The concrete requirements were captured FIRST as three per-app specs —
`procest/openspec/changes/first-time-setup`, `shillinq/.../first-time-setup`,
`pipelinq/.../first-time-setup` — which is what this ADR generalises.

## Decision

Introduce an **abstract first-time setup wizard**, owned by
`@conduction/nextcloud-vue` and declared in the app manifest, with a standard
server-side action contract.

1. **Manifest `setup` block** (v2 schema, canonical copy in
   `hydra/scripts/schemas/app-manifest-v2.schema.json`): `{ enabled, version,
   completionConfigKey, steps[] }`. Each step has `id`, `type`, `title`,
   `required`. Built-in step types — `info`, `config-fields` (render a JSON Schema
   via `fieldsFromSchema`, write via the app's settings POST), `choice` (single/
   multi-select bound to an app-config key), `run-action` (POST a server-side
   action, show progress/result), `summary` (recap + `observability.health.checks`),
   `component` (escape hatch). This is the **hybrid** model: declarative step types
   plus a `#step-<id>` Vue slot for bespoke steps.

2. **`CnSetupWizard`** wraps `CnWizardDialog`, rendering the manifest steps and
   reusing the SAME settings components the admin pages use (so config UI is
   written once and shown in two surfaces).

3. **Block-on-required gating.** A new `CnAppRoot` `setup` phase (after
   dependency-check, mirroring `CnDependencyMissing`) gates the shell when any
   `required` step is unmet; optional steps auto-open once (after the "help us"
   modal) and are dismissible. Driven by a `useSetupStatus(appId, manifest)`
   composable parallel to `useAppStatus`.

4. **Server-side setup contract** (the privilege fix): each app exposes
   `GET /apps/{app}/api/setup/status` → `{ version, completed, steps }` and
   `POST /apps/{app}/api/setup/action/{actionId}` (admin-only, CSRF) that runs the
   named action **with system privileges** (the `_rbac:false` / admin-context path
   already used by `InitializeSettings`), so seeding succeeds regardless of the
   requesting user's RBAC, and so it works on CLI/automated installs. The wizard
   NEVER writes OpenRegister objects directly from the browser. A `run-action` MAY
   be rejected (HTTP 422) while a prerequisite required step is unmet (shillinq C2
   enforced at the server, not just disabled in the UI).

5. **Admin-page entry.** `CnAdminSettingsShell` surfaces two actions — "Run setup
   wizard" and "Help us / Suggest a feature" — so both modals are reachable from
   the admin page (not personal settings).

## Consequences

- One shared wizard + contract replaces per-app onboarding one-offs; new apps get
  a setup flow by declaring `manifest.setup` + implementing two endpoints.
- Seeding becomes UI-triggerable AND reliable on every install path, because it
  runs server-side privileged — closing the RBAC + "repair silently skipped" gaps
  (the immediate motivation: procest bezwaar/beroep).
- The `summary` step's health check ties into ADR-040 (AppHost observability), so
  setup completion is observable via `/api/health`.
- Apps must move install-time seeding behind the `setup/action` contract (the
  repair step stays as a best-effort, with the action/command as the reliable path).
- Rollout is OpenSpec-first: per-app specs (done) → this ADR + a `nextcloud-vue`
  `cn-setup-wizard` change → build → per-app adoption.

## Related

- ADR-040 (AppHost declarative observability — health checks reused by `summary`).
- ADR-022 (apps consume OpenRegister abstractions — seeding via ObjectService).
- ADR-004 (modal isolation; initial-state pattern for `loadState`).
- Per-app specs: `procest|shillinq|pipelinq /openspec/changes/first-time-setup`.
