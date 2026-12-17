# ADR-076: App Scaffold and Settings Plane Are AppHost Services

> **Keeps ADR-076; a second document shared this number until 2026-08-26.**
> [Setup Work Belongs to Install, Upgrade or Cron](adr-106-request-lifecycle-work-placement.md) also claimed `ADR-076` and is now **ADR-106**. This document keeps
> the number because the fleet's citations of "ADR-076" overwhelmingly mean it.
> A pre-2026-08-26 citation reading "ADR-076" may still intend ADR-106 — check the
> surrounding sentence.

> Renumbered from ADR-066 on 2026-07-29 — that number was already taken by
> adr-066-cross-app-leaf-registration (2026-07-26) when the fleet-drift-sweep
> branch landed. Content unchanged.

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

The 2026-07-26 fleet-wide backend sweep (22 apps) found the settings/config
plane is the single most copy-forked subsystem in the fleet:

- **Four settings-endpoint dialects**: OR `index/update/load/rebase`
  (`openregister/lib/Controller/SettingsController.php`, 1061 lines), OC
  `index/create/load/manualImport`, nldesign 23 per-key endpoint pairs
  (`nldesign/lib/Controller/SettingsController.php:215-813`), app-versions
  inline in one ApiController. Leaf apps carry a fifth shape
  (`index/create/load` trio).
- **SettingsService near-clones ×10+**: petstore (213 ln), portaliq (196,
  byte-level clone of petstore), scholiq (220), planix (698), openbuild (367),
  decidesk (368), hermiq (220), doriath (850), procest (1363) — and two
  monsters that grew sideways: softwarecatalog **7,354 lines** behind a
  **3,800-line / 78-method SettingsController** (also hosting stats, SSE
  progress, ArchiMate import/export, an SMTP mail stack), and shillinq
  **3,296 lines** (~20 `seed*()` demo-data methods inside the settings
  service, plus API drift: `loadConfigurationForced()` vs
  `loadConfiguration(bool $force)`).
- **PreferencesController copy-pasted into 11 apps** (152–178 lines each,
  same docblock, same getPreference/setPreference pair): openbuild, decidesk,
  hermiq, launchpad, softwarecatalog, larpingapp, zaakafhandelapp, pipelinq,
  petstore, portaliq, shillinq.
- **AdminSettings implemented 3 ways**: bespoke `implements ISettings`
  (petstore, portaliq), `IDelegatedSettings` (shillinq, docudesk), and the
  AppHost `GenericAdminSettings` (planix aliases it, scholiq subclasses it in
  39 lines — the target state).
- **ActionAuthService forked 4×** (~250 lines each: hermiq, launchpad,
  petstore, portaliq — petstore↔portaliq differ only in namespace+SPDX) while
  scholiq consumes the AppHost `GenericActionAuthService` in a 40-line stub.
- **Register-config resolution triplicated**: OC `ResolvesRegisterConfiguration`
  trait (adr-049-aware, best shape), docudesk `RegisterDiscoveryService` +
  `OpenRegisterResolver`, OR `RegisterResolverService`.
- **The nullable resolver anti-pattern**: `getObjectService(): ?ObjectService`
  catch-Throwable→null helpers copy-pasted across SettingsControllers
  (softwarecatalog :117, larpingapp :99, procest :91, pipelinq :92, OR :184,
  docudesk :105). Silent-null on missing foundation violates ADR-049 and is
  the unsafe-auth-resolver shape when reused before guarded operations.
- **Register import drift**: repair-step import (`InitializeSettings` /
  `InitializeRegister`, 5 near-copies) vs docudesk's lazy first-request import
  via `SettingsInitializer` (no repair step at all) vs zaakafhandelapp which
  ships **no register JSON and no import step**.

OpenRegister already ships an AppHost layer
(`openregister/lib/AppHost/{Controller,Service,Settings,Repair,Observability,...}`)
with `GenericAdminSettings`, `GenericActionAuthService`, `IMetricsProvider`,
and `IHealthCheckProvider` — but adoption is voluntary and most apps predate
it, so the scaffold keeps propagating by copy-paste. Template fixes do not
propagate (portaliq still ships petstore's `ExampleToolProvider` under the
example name).

## Decision

1. **The app scaffold is an AppHost consumable, not a template to copy.**
   OpenRegister's AppHost layer is extended to own, as generic services with
   published contracts:
   - `GenericSettingsService` + a thin `GenericSettingsController` base —
     the canonical `index/update/load` shape (one envelope, ADR-050), with
     `loadConfiguration(bool $force)` as the only import signature.
   - `GenericPreferencesController` — per-user key/value preferences; the 11
     app copies are deleted in favour of subclass-or-route-through.
   - `GenericAdminSettings` (exists) — bespoke `ISettings` implementations in
     apps are a defect.
   - `GenericActionAuthService` (exists) — the 4 app-local ~250-line copies
     migrate to scholiq-style stubs.
   - A register-config resolver contract seeded from OC's
     `ResolvesRegisterConfiguration` trait (explicit ADR-049 fail-mode:
     empty config ⇒ explicit error, never silent null).
2. **Settings endpoints follow one dialect**: `index` (read merged config),
   `update` (write), `load` (import register config with `force` flag).
   Extra domains (stats, import/export, email, SSE) live in their own
   controllers — a SettingsController with more than the canonical surface is
   review-blocking (the softwarecatalog monolith is the counterexample).
3. **Register import happens at install/upgrade via a repair step**, never
   lazily at request time. Seed/demo data never lives in a SettingsService —
   it belongs in guarded repair steps (see ADR-069).
4. **The nullable `getObjectService()` resolver is banned** for anything that
   guards behaviour. Foundation-missing is an explicit, logged, fail-closed
   condition (ADR-049).

## Known violations at HEAD (2026-07-26)

Migrate-or-exception per ADR-022's exception clause: softwarecatalog
settings monolith; shillinq seed-monolith + `loadConfigurationForced`;
nldesign per-key dialect; 11 PreferencesController copies; hermiq/launchpad/
petstore/portaliq ActionAuthService copies; docudesk lazy register import;
zaakafhandelapp missing register JSON + import; nullable-resolver sites above.

## Consequences

- New apps start from consumption, not from the petstore copy; scaffold fixes
  ship once in AppHost and reach the fleet on upgrade.
- OR must treat the AppHost contracts as public API with deprecation
  discipline (same bar as ObjectService).
- Implementation is sequenced via
  `openregister/openspec/changes/apphost-settings-plane/`.

## Related
ADR-015 (common patterns), ADR-022 (consume OR abstractions), ADR-023
(action authorization), ADR-040 (AppHost declarative observability — this ADR
extends its boilerplate-offload principle to the settings plane), ADR-049
(config fail-mode), ADR-050 (response envelope).
