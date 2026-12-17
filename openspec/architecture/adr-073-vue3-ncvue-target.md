# ADR-073: The Vue 3 nc-vue Line (v2.x) Is the Fleet Target; Beta Pins Must Not Drift

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

Verified state at HEAD (2026-07-26), `@conduction/nextcloud-vue` dist-tags:
`beta: 1.0.0-beta.223` (Vue 2 line), `vue3: 2.0.6` (Vue 3 line).

| App | nc-vue pin | Vue |
|---|---|---|
| procest | ^2.0.1 | 3.5 ✅ |
| hermiq | ^2.0.5 | 3.5 ✅ |
| openregister | ^1.0.0-beta.220 | 2/3 dual |
| docudesk ^b.221 · openbuild ^b.221 · shillinq ^b.221 · nldesign ^b.218 · hrmq ^b.215 · opencatalogi/softwarecatalog/larpingapp/pipelinq/decidesk/doriath/launchpad/petstore/portaliq/scholiq ^b.213 · zaakafhandelapp/openconnector/planix **^b.190** | 1.0.0-beta.* | 2.7 ❌ |
| app-versions | none | 3.5 (no nc-vue) |

Two problems:

1. **Vue 2 EOL exposure**: 19 apps sit on Vue 2.7 + the beta line. Vue 2 is
   end-of-life; the cross-app leaf-render problem is Vue-major-bound
   (hermiq V3 leaves crash under V2 hosts), so a mixed fleet keeps paying an
   interop tax. procest and hermiq prove the Vue 3 line works in production
   (procest with compat fully removed).
2. **Beta-pin drift inside the Vue 2 line**: pins span beta.190 → beta.223
   (33 releases). Apps on beta.190 (zaakafhandelapp, openconnector, planix)
   are missing months of fixes — including classes of bug the fleet already
   diagnosed (editable-forwarding, kebab-case model listeners). Every
   diagnosis made on one beta version is unreliable on another.

## Decision

1. **Target state: every app consumes `@conduction/nextcloud-vue` `^2.x`
   (the vue3 dist-tag line) on Vue 3.5+.** New apps start there
   (app-versions adds nc-vue v2 when it first needs shared components).
2. **Migration order** maximises absorption leverage (ADR-072 shrinks the
   surface to port): first the apps with the fewest custom views (petstore,
   portaliq, planix, larpingapp), then the mid-size fleet, then the three
   heavy custom-view apps (openregister, softwarecatalog, zaakafhandelapp —
   the last pending its ADR-022 remediation, which deletes most of its
   frontend anyway). openregister's dual `^2.6 || ^3.0` support makes it the
   pivot, not the blocker.
3. **Beta-pin freshness rule (interim, Vue 2 line)**: until an app migrates,
   its pin must stay within 5 releases of the current beta dist-tag; CI
   dependency bumps (the existing dep-bump PR wave mechanism) enforce it.
   An app that cannot bump documents the blocker in its repo.
4. **One migration recipe** is maintained (seeded from the procest
   migration: build against lib source, CnAppRoot compat notes,
   Vue-3 build recipe) so each app's port is mechanical.
5. **Leaf interop**: until the fleet converges, cross-app leaves follow the
   `mount(el, props)` escape hatch (leaf-render Vue-major-bound finding);
   after convergence that hatch remains for third-party leaves only.

## Consequences

- Retires the Vue 2 security/EOL exposure and the V2/V3 leaf-interop tax.
- nc-vue team maintains the vue3 line as primary; the beta line enters
  maintenance (fixes only) once >half the fleet has migrated.
- Tracked as a fleet programme; per-app migration issues follow the
  standard opsx flow.

## Related
ADR-004, ADR-061, ADR-071/072 (shrink-then-port), procest/hermiq migration
references, cross-app-leaf-render finding (hermiq#42/#44).
