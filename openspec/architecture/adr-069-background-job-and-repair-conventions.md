# ADR-069: Background-Job, Repair-Step, and Listener Conventions

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

Operational plumbing has drifted into every possible variant:

- **Job directory conventions ×3**: `lib/BackgroundJob/` (most apps),
  `lib/Cron/` (openconnector, opencatalogi, hermiq, scholiq, one file in
  procest), and both at once — OR carries `Cron/` (11) **and**
  `BackgroundJob/` (38); launchpad splits `BackgroundJob/` and `lib/Job/`;
  **shillinq uses all three** (`BackgroundJob/` 10, `Cron/` 10, `Job/` 1).
- **A shipped double-execution bug**: shillinq `appinfo/info.xml` registers
  the same behaviour twice from two dirs — `:51
  BackgroundJob\HorizonRollingJob` + `:58 Cron\HorizonRollingJob`, and `:52
  BackgroundJob\CancelUnconfirmedAppointments` + `:65
  Cron\CancelUnconfirmedAppointmentsJob`. Both are scheduled; every cron pass
  risks double execution/races.
- **Two registration mechanisms**: info.xml `<background-jobs>` vs
  runtime registration (launchpad via a `Repair/RegisterBackgroundJobs`
  step; others in `Application.php`).
- **Raw `\OCP\BackgroundJob\Job` subclasses** skip TimedJob interval
  throttling: procest `StufRetryJob`, pipelinq `WalkInQueueRebalanceJob` —
  the poison-job/fleet-cron incident class.
- **Dev fixtures shipped as production repair steps**: doriath ×8
  `SeedDevelopment*`, hermiq ×8 `Seed*`, openbuild `SeedApplicationTemplates`,
  shillinq's ~20 `seed*()` methods inside its SettingsService — with
  divergent (or no) guards on when they run on a customer install.
- **Listener dir naming split**: `EventListener/` (softwarecatalog,
  zaakafhandelapp) vs `Listener/` (larpingapp, procest, pipelinq) — breaks
  tooling globs.
- Copy-diverged `LogCleanUpTask` in OR and openconnector; register-import
  repair steps under two names (`InitializeSettings` vs `InitializeRegister`,
  5 near-copies — consolidated by ADR-076).

## Decision

1. **One directory: `lib/BackgroundJob/`.** `lib/Cron/` and `lib/Job/` are
   deprecated; new jobs never land there, existing ones move opportunistically.
2. **One registration point: `appinfo/info.xml` `<background-jobs>`.**
   Runtime registration is reserved for genuinely dynamic jobs (QueuedJob
   dispatch), not for TimedJob schedules.
3. **Every scheduled job extends `TimedJob` or `QueuedJob`** — raw `Job`
   subclasses are review-blocking (interval throttling is the fleet's
   poison-job defence).
4. **A behaviour is registered exactly once.** Two registered jobs with the
   same responsibility is a defect (shillinq case above must be fixed by
   deleting one implementation).
5. **Dev/demo seed data never ships in an unguarded production path.** Seeds
   live in repair steps gated on an explicit dev-mode config flag (single
   canonical check, from ADR-076's settings plane) — never in
   SettingsService, never unguarded.
6. **One listener dir: `lib/Listener/`.**
7. Generic log-cleanup graduates to an AppHost-provided job (one
   implementation, per-app retention config).

## Known violations at HEAD (2026-07-26)

shillinq double registrations (fix immediately); OR's dual Cron/BackgroundJob
dirs; launchpad `lib/Job/` + repair-step job registration; hermiq/scholiq/
opencatalogi/openconnector `lib/Cron/`; procest `StufRetryJob` + pipelinq
`WalkInQueueRebalanceJob` raw-Job; doriath/hermiq/openbuild/shillinq seed
fixtures; EventListener/ dirs in softwarecatalog + zaakafhandelapp.

## Consequences

- Tooling (gates, gitignore globs, audits) can rely on one layout; the
  poison-job class shrinks structurally.
- Mechanical gate candidate: job-dir + raw-Job + double-registration checks
  are grep-shaped and should join run-hydra-gates.sh.

## Related
ADR-015, ADR-076 (settings plane owns the dev-mode flag + import steps),
one-poison-bg-job incident (doriath#119/openregister#2122).
