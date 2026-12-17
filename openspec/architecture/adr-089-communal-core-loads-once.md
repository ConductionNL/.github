# ADR-089: The Communal Core Is Shrunk Before It Is Shared

## Status
Proposed

## Date
2026-08-15 (fleet bundle-weight investigation)

## Context

ADR-004 settled how a **single app** shares the communal core between its own
entry points: `splitChunks` cache groups emit `<app>-shared-nc-vue.js` and
`<app>-shared-vendor.js`, and each widget's `load()` adds them in order
vendor → nc-vue → entry. That decision works and is not in question here.

What it does not address is what happens when **several Conduction apps render on
one page**, which is the normal case on `/apps/dashboard/` and on any launchpad
workspace with bridged widgets.

### Measured, 2026-08-15

Each app emits its own copy of the same library:

| App | `-shared-nc-vue.js` |
| --- | --- |
| softwarecatalog | 10.16 MB |
| opencatalogi | 9.74 MB |
| docudesk | 9.69 MB |
| portaliq | 9.68 MB |
| pipelinq | 7.30 MB |

**48.61 MB** of near-identical library code across five checkouts, before any
app-specific code. On `/apps/dashboard/` the browser downloaded **147.58 MB of
uncompressed JS across 71 files**, including 20 dashboard-widget bundles drawn
from eight different apps.

### Why webpack cannot fix this

Nextcloud serves every app from its own path — `/custom_apps/<app>/js/...` — and
each app injects its scripts through its own `Util::addScript()` calls. Two apps
on one page are two different URLs holding two copies of the same bytes. **No
bundler configuration can deduplicate across independently built bundles**, because
each build only ever sees its own module graph. This is a deployment-topology
constraint, not a build-tuning problem, and it is the reason this ADR exists
separately from ADR-004.

### Three findings that change the order of work

**1. The core is not one version today.** All 17 apps *declare* and *lock*
`@conduction/nextcloud-vue@2.2.0-vue3.16`. The versions actually installed span
six: `2.2.0-vue3.3`, `-vue3.6`, `-vue3.9`, `-vue3.10`, `-vue3.16`, and
`3.0.0-vue3.2` — the last of which **returns 404 on npm and was never published**.
A shared singleton is not merely hard while versions differ; it is incoherent.
Alignment is a prerequisite, not a follow-up.

**2. The core vendors its dependencies into its own published bundle.**
`@conduction/nextcloud-vue` ships **29 packages, 13 MB, inlined under
`dist/esm/node_modules/`** — apexcharts (2.16 MB), leaflet (1.26 MB), dexie
(0.79 MB), codemirror, marked, dompurify, ajv among them. Those bytes travel with
the library into every consumer that imports from it, whether or not that consumer
uses charts or maps.

Nine of the vendored packages are *also* declared in app `package.json` files —
`dompurify` and `marked` by 17 apps, `dexie` by 16, `ajv` by 9. **That is not
double bundling.** Checked against source rather than inferred: shillinq, pipelinq
and decidesk import none of apexcharts/leaflet/dexie/dompurify anywhere in `src/`;
opencatalogi imports `dompurify` in one file, procest `leaflet` in one. A declared
but unimported dependency does not reach the bundle. So those 9 are **dead
declarations** — install weight, lockfile churn and `npm audit` surface, not
shipped bytes.

The two problems are therefore separable, and only the first is about page weight:

- **Library-side**: inlined dependencies should be `peerDependencies` or build
  `externals`, so a consumer that never renders a chart never ships apexcharts.
- **App-side**: ~9 dependencies are declared and unused across the fleet and should
  simply be removed.

**3. Most of the remaining weight is avoidable without sharing anything.**
`@nextcloud/vue` declares **no `sideEffects` field**, so webpack must assume every
module has side effects and the barrel import cannot tree-shake. Fleet-wide there
are **726 barrel imports against 50 deep imports** (openregister alone: 190 barrel,
0 deep). The consequence is concrete: `emoji-mart-vue-fast` at **872 KB** and the
`remark`/`unified` chain are pulled into a *catalogue widget* that uses neither.
By contrast `@conduction/nextcloud-vue` **does** declare `sideEffects` correctly,
so our own library is already shakeable — the loss comes from how apps import
the upstream one.

## Decision

1. **Stop vendoring the library's dependencies into its published bundle.**
   The 29 packages under `dist/esm/node_modules/` become `peerDependencies` or
   build `externals`, so a consumer resolves one copy through its own tree. This is
   the single highest-leverage change available: it is made once, in one repo, and
   every consumer benefits without any app-side work.

2. **Shrink before sharing.** Migrate app code from barrel imports
   (`from '@nextcloud/vue'`) to deep imports
   (`from '@nextcloud/vue/components/NcButton'`), which bypass the un-shakeable
   barrel. This requires no architectural change, no coordination between apps,
   and is measurable per app.

3. **Version alignment is a precondition for any sharing work.** The fleet MUST
   install what it locks. Enforced mechanically — see the drift gate in
   ADR-090 — rather than by convention, because declared and locked were already
   uniform while six machines disagreed.

4. **Cross-app sharing, when we do it, uses a host app that owns the library and
   exposes it on a global**, following the precedent openregister already sets with
   `window.OCA.OpenRegister.integrations`. Consuming apps mark the library
   `external` in webpack and read the global.

5. **Module Federation is rejected for now.** It solves this cleanly in principle,
   but it requires a shared runtime negotiated at load time across bundles built by
   independent repos and release cycles, and a failure mode where one app's
   federated remote is stale is significantly worse to diagnose than duplicate
   bytes. Revisit only if (1)-(4) prove insufficient.

## Consequences

- Apps get materially lighter without any cross-app coupling, so the cheap win is
  available immediately and independently per app.
- The global-singleton route couples consuming apps to a host app being enabled and
  loaded first. That ordering must be explicit, and an app MUST degrade to its own
  bundled copy rather than break when the host is absent.
- A single shared instance means a library upgrade becomes fleet-wide and atomic:
  faster to roll out, but no longer possible to stage per app. This is the real
  trade and should be taken deliberately.
- Deep imports are more verbose and easy to regress. Worth a lint rule
  (`no-restricted-imports` on the barrel) once the migration is done, or the
  ratchet slips back.
