# ADR-106: Setup Work Belongs to Install, Upgrade or Cron — Never to a Request

> **Renumbered ADR-076 → ADR-106 on 2026-08-26.** `ADR-076` was claimed by two
> documents at once. It stays with [App Scaffold and Settings Plane Are AppHost Services](adr-076-apphost-settings-plane.md), which is what the
> fleet's citations overwhelmingly mean by "ADR-076"; this document moved to the
> next free number. Existing citations reading "ADR-076" that intend *this*
> document were already ambiguous and are not rewritten — 1,640 files across 20
> repositories cite the duplicated numbers, and each citation needs reading to
> know which document it means. This note is how such a citation is resolved.

- **Status**: Proposed
- **Date**: 2026-07-30
- **Applies to**: every Nextcloud app in the fleet

## Context

An OpenRegister object create took 13.7 s. Almost none of it was the write —
the insert is 76 ms. The cost was setup work that had drifted onto the
per-request path, and it got there one reasonable-looking commit at a time.

Two concrete instances, both measured on the development instance
(2026-07-29/30, 92 enabled apps, ~1,929 schemas, 2,728 magic tables):

**DocuDesk ran a full OpenRegister configuration import on every request.**

```
OC::handleRequest → AppManager->loadApps → Coordinator->bootApp
  → DocuDesk\Application->boot
    → SettingsService->initialize
      → SettingsInitializer->initialize
        → OpenRegister\ConfigurationService->importFromApp
          → ImportHandler->autoCreateRegisterIfApplication
            → SchemaMapper::find() ×14
```

It *had* a version gate. The gate read `configuration_version`, and **nothing
ever wrote that key** — not the app, not OpenRegister — so it sat at its
`'0.0.0'` default forever and the gate could never close. Cost: **354 ms →
255 ms median once the key was set, ~28 % of every request to the whole
instance** (docudesk#351).

**DocuDesk's `EnrichmentRunner` answered a boolean by discovering everything.**
`isEnrichmentEnabled()` called `getAllSettings()` — the admin-settings payload,
which walks every register and every schema — to read three `IAppConfig`
booleans. **1,471 `SchemaMapper::find()` calls per object create**, on 1,471
*distinct* schemas, so no cache could have helped (docudesk#350).

Neither was a silly mistake. Both are what happens when "make sure our config
is present" is easiest to express at the point where the code already runs.

### Why apps drift into this

`repair-steps` only run on `occ upgrade`. On a development instance the app is
bind-mounted and its version rarely changes, so the repair step effectively
never runs and the app appears broken. The path of least resistance is to
"ensure" the same thing from `boot()`, where it definitely runs — and then it
runs on **every request, forever**.

`OCA\OpenConnector\AppInfo\Application::ensureRegisterBootstrapped()` is this
pattern done correctly: it invokes a repair step from `boot()`, but gates on
`register_bootstrapped_version` **and persists it** (verified populated at
`0.3.3`). It works, and it is still one unset config key away from running a
repair step on every request.

### What the fleet actually does per request

Audited all 24 apps' `boot()` and `register()` bodies (2026-07-30), stripping
`register*()` calls and closure bodies so only code that executes at that
moment is counted:

- **`register()` is essentially free and its size does not matter.**
  OpenRegister makes **315** registration calls across a 4,249-line
  `Application.php` and its `register()` costs **0 ms**, because they store
  lazy closures. All 92 enabled apps finish registering by **~24 ms**.
- **`boot()` is where per-request work hides.** Flagged: docudesk (the import,
  now fixed), openconnector (`ensureRegisterBootstrapped`, correctly gated),
  pipelinq (5 eager `container->get()`), opencatalogi (4), openregister (2 +
  a fleet-wide event dispatch), softwarecatalog (3 APCu-cached config reads).
  16 apps do nothing flagged.
- **Eager work in `register()` is rare**: 13 findings fleet-wide, mostly
  `class_exists()`.

## Decision

Work is placed by **how often it needs to happen**, not by where it is
convenient to call:

| When it must happen | Where it goes |
|---|---|
| once per install | `repair-steps/install` |
| once per version | `repair-steps/post-migration`, gated on a **persisted** version key |
| to correct drift, or because a repair step may not have run | a `TimedJob` with an interval matched to how fast the thing actually drifts |
| in response to something changing | an event listener on that change |
| every request | **wiring only** — `registerService`, `registerEventListener`, and equivalents |

### Rules

1. **`register()` MUST contain only registration calls.** No
   `container->get()`, no config reads, no `class_exists()`, no filesystem or
   database access. Registrations are lazy closures; resolving anything at
   registration time defeats that and instantiates a dependency graph on every
   request.

2. **`boot()` MUST NOT perform setup, provisioning, validation or import.**
   Not "ensure the register exists", not "import our configuration", not
   "validate our schemas". Those are install/upgrade or cron concerns. `boot()`
   may register providers into a registry and dispatch a wiring event; that is
   the boundary.

3. **A version gate MUST persist its version in the same code path that does
   the work.** A gate whose key is only ever read is not a gate. The write MUST
   be adjacent to the work it guards, so the two cannot be separated by a later
   edit.

4. **If a repair step "might not have run", the fallback is a cron job, not
   `boot()`.** A `TimedJob` converts an unbounded per-request cost into a
   bounded periodic one, and it is the correct home for drift correction.

5. **A cheap-looking predicate MUST NOT reach an expensive aggregate.** An
   `is*Enabled()` that resolves the admin-settings payload is the defect
   pattern. Answer a boolean from the values the boolean needs.

6. **Cron intervals MUST be justified by drift rate.** OpenRegister currently
   registers 31 jobs, 8 of them at 60 s; that fleet of wake-ups is itself
   measurable load (an idle instance was observed doing 18 schema sequential
   scans and 356 commits per 4 seconds). An interval is a claim about how fast
   the underlying state changes and should read as one.

## Consequences

- Per-request cost stops growing with the number of features. The failure this
  ADR addresses is cumulative: each addition was individually cheap.
- Apps that relied on `boot()` as a repair-step safety net need a cron job.
  That is more code than an `ensure*()` call in `boot()` — deliberately, since
  it makes the cost visible and bounded.
- Some drift correction becomes eventually-consistent rather than immediate.
  Where that is unacceptable, the requirement is an event listener on the thing
  that changes, not a per-request check.

## Verification

A mechanical gate should flag, in `lib/AppInfo/Application.php`:

- any `container->get()`, `OC::$server->`, `class_exists()`, config read,
  filesystem or database access inside `register()`;
- any call matching `import*`, `initialize`, `ensure*`, `provision*`,
  `validate*`, `backfill*`, `migrat*` inside `boot()`;
- any read of a `*_version` config key inside `boot()` whose matching
  `setValue*` write does not exist anywhere in the app.

The third check is the one that would have caught DocuDesk, and it is the
cheapest of the three: a read with no corresponding write is a static fact.
