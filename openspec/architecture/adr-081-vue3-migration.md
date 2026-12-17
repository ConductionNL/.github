# ADR-081: Adopt Vue 3 across the fleet — the shared library moves first, or nothing moves

> **Keeps ADR-081; two other documents shared this number until 2026-08-26.**
> [Money and effort have one home each](adr-107-money-and-effort-ownership.md) is now **ADR-107**.
> [Public Surface Placement](adr-108-public-surface-placement.md) is now **ADR-108**.
> This document keeps the number because the fleet's citations of "ADR-081"
> overwhelmingly mean it. A pre-2026-08-26 citation may still intend one of the
> others — check the surrounding sentence.

> **Renumbered 066 → 081 on 2026-08-04.** This ADR was written as ADR-066 on
> 2026-07-18 and then sat on an unmerged local branch. In the meantime
> [ADR-066](adr-066-cross-app-leaf-registration.md) (narrow lifting of the
> ADR-041 moratorium) was accepted on 2026-07-25 and took the number. Nothing
> about this decision changed; only its identifier. Any older note or commit
> message calling the Vue 3 migration "ADR-066" means this document.

## Status
**Accepted — implemented.** The migration described here has since completed
fleet-wide. See **Outcome (2026-08-04)** below for what was predicted correctly,
what was not, and what is still outstanding.

## Date
2026-07-18 (written) · 2026-08-04 (landed, after completion)

## Context

The fleet is on **Vue 2.7**, which is end-of-life. Every modern front-end
capability we now want is gated on Vue 3: the flow-builder direction
(ADR-065) needs a graph canvas, and every maintained option — Vue Flow
(`@vue-flow`, which n8n itself runs), rete.js, the whole ecosystem — is
**Vue-3-only**. We have already paid for this twice: procest's `@vue-flow`
editor died at 272 build errors (ADR-065), and `CnGraphCanvas` had to be
hand-rolled on Vue 2.7 to avoid the same wall.

This ADR records the decision to migrate, and the one structural fact that
dictates its shape.

### The blocking fact (verified 2026-07-18)

**`@conduction/nextcloud-vue` is a hard gate. The fleet cannot migrate
app-by-app.** Three findings, each verified against the code:

1. **All 21 consumer apps alias the lib to its source.** Every app's build
   sets `USE_LOCAL_LIB` (default on), aliasing `@conduction/nextcloud-vue`
   to `../nextcloud-vue/src`. They consume the lib's Vue-2 source directly.
2. **The lib re-exports all of `@nextcloud/vue`.** `src/index.js` does
   `export * from '@nextcloud/vue'`, so the lib's public API *is* the
   upstream lib's API. `@nextcloud/vue` **v8 = Vue 2.7**; **v9 = Vue 3**.
   The two are separate, mutually exclusive packages.
3. **The lib peer-depends on `vue ^2.7.0` + `@nextcloud/vue ^8.0.0` +
   `vue-frag`** (a Vue-2-only fragment polyfill), and still calls
   `Vue.extend`.

The moment any consumer flips to Vue 3, its import of the lib breaks at
build time. The one app already on Vue 3 — `app-versions` (Vue 3.5 +
`@nextcloud/vue` 9.5 + Vite, with a shipped bundle) — reached it **only by
importing zero `@conduction` code**. That is the existence proof, and it is
not a template the other 20 can copy while they depend on the lib.

### What the migration surface actually is (verified)

The lib is **329 components**. The scary counts are mostly mechanical:

| Pattern | Count | Nature |
| --- | --- | --- |
| `this.$set` / `$delete` | 383 | Proxy reactivity makes it unnecessary — codemod |
| `.sync` | 59 | → `v-model:x` — codemod |
| `$scopedSlots` | 79 | → `$slots` — codemod |
| `beforeDestroy`/`destroyed` | 56 | → `beforeUnmount`/`unmounted` — codemod |
| `$listeners` | 17 | → `$attrs` — mostly manual, low volume |
| `.native` | 15 | drop the modifier — manual, low volume |
| `filters:` | 6 | → methods/computed — trivial |
| functional components | 2 | → stateful — trivial |
| event bus (`$on`/`$off`) | **0** | the worst pattern — absent |
| `createLocalVue` in tests | **0** | the worst test-utils breaker — absent |

`~70%` is codemod-able. The store is **Pinia** (migration-neutral). The
genuinely non-mechanical work is small and located:

- **The manifest-v2 renderer's `Vue.extend`/`_Ctor` workarounds** (3 sites,
  `pageTypes.js` / `CnActionsMenu` / `CnPropertyValueCell`) were fixes for
  *silently-swallowed modals*. Vue 3 removes `Vue.extend`; these must be
  **live-verified**, not trusted to green CI.
- **`CnAppRoot`** — a 2700-line Options+Composition hybrid with 51-site
  provide/inject reactivity using Vue-2-specific tricks.
- **`vue-frag` removal** — changes `$attrs` fall-through on exactly the
  dynamically-mounted components.
- **`@nextcloud/vue` v9's `v-model` unification** — ~20 components move
  `value`/`checked` → `modelValue`; not auto-fixable (coordinated
  author+consumer change).

### What de-risks it (verified upstream)

- **`@nextcloud/vue` v9 is stable** (since 2025-09-25, now 9.9.0), pairs
  with **NC 33** (v9 targets NC 31+, visual compat 32+), and v8 is still
  maintained in parallel — the dual-major model is proven upstream.
- **Vite is NOT required.** `@nextcloud/webpack-vue-config@7` declares
  `vue: ^2.7.16 || ^3.5.13` + `vue-loader ^17` — webpack 5 builds Vue 3.
  The 21 webpack apps keep their build tool.
- **A real component already runs on Vue 3.** `CnGraphCanvas` — unchanged —
  was built with `@vitejs/plugin-vue` and driven in a browser on the Vue 3
  runtime (drag, connect, keyboard, zoom all verified). The path is not
  theoretical.

## Decision

### 1. The fleet adopts Vue 3, lib-first

`@conduction/nextcloud-vue` migrates to Vue 3 **before any consumer app**.
Until it does, only lib-free apps (the `app-versions` pattern) can be on
Vue 3. This is not a preference; it is forced by the three blocking facts.

### 2. Two parallel major lines, mirroring Nextcloud's own model

- The current **Vue 2.7 line stays on a maintenance branch** and keeps
  shipping to the 21 apps in production (`1.0.0-beta.*`, dist-tag `beta`).
- The **Vue 3 line is a new major** (`2.0.0-alpha.*`), published under a
  **distinct dist-tag (`vue3`)** — never `latest` and never `beta`, both of
  which consumers track. Publishing Vue 3 to a consumed tag would break the
  fleet instantly.

The two lines coexist until the last app crosses.

### 3. `@vue/compat` is a lib-internal staging tool, not a fleet bridge

`@vue/compat` runs Vue-2 code on the Vue 3 runtime with deprecation
warnings. It cannot span the `@nextcloud/vue` v8→v9 API gap (separate
packages), so it does **not** let apps skip the gate. Use it *inside* the
lib's migration to get the 329 components onto the Vue 3 runtime, drive
warnings to zero, then remove it before the stable Vue 3 major.

### 4. Keep webpack for consumers; the lib may adopt Vite internally

No Vite mandate on the 21 apps. The lib's own build swaps `rollup-plugin-vue`
→ `@vitejs/plugin-vue` (+ `@vue/compiler-sfc`); whether the lib build stays
Rollup or moves to Vite is a lib-internal call, weighted by the
`preserveModules` chunked-ESM tree-shaking consumers depend on.

### 5. Tests move to Vitest; Pinia pins to 2.3 during the straddle

`@nextcloud/vue` v9 is ESM-only, which fights Jest's CJS transform; the
upstream direction (and the lib's own harness) is **Vitest**. Pinia 2.x
spans Vue 2.7 and 3 — pin `pinia@^2.3` through the straddle, bump to 3/4
only after the fleet is fully across.

### 6. Migration order: lightest app first

After the lib ships its Vue 3 major, apps migrate **one at a time, lightest
own-debt first** — larpingapp/scholiq/portaliq/petstore (0 own patterns —
pure lib smoke tests) → heaviest last (openregister 192, zaakafhandelapp
186, hermiq 96, openconnector 80 — mostly `.sync`). Each app: codemod pass,
Vitest conversion, live UI verification. Gate each cutover on the app's NC
server version (v9 needs NC 32+ for correct visuals).

**What an app CAN do ahead of the lib, and what it cannot** (verified on
procest + openbuild, 2026-07-18):

- **Ahead is safe:** compile-clean the app under compat (the
  `<template v-for>` key change, the explicit-`#default` + loose-children
  slot fix — both hard Vue 3 rules independent of v9). procest reached
  230/230 and openbuild 121/121 this way, each with the
  `check:vue3-compile` sweep as a ratchet on a `feat/vue-3` branch.
- **Ahead is NOT safe — the `.sync`/`v-model` codemod is gated on v9.** The
  correct target is contract-dependent: `:checked.sync`/`:value.sync` on
  nc-vue input components become **`v-model=`** (v9 unified `checked`/`value`
  → `modelValue`), *not* `v-model:checked`; `:open.sync`/`:show.sync` depend
  on each child's v9 model. Converting before the child components are on v9
  binds a model that does not exist — a **silent no-op**, not a build error.
  So the per-app `.sync` codemod runs **with** the v9 rebase, never before.
  Compile-clean-under-compat is the correct "prep done" state for a consumer
  app until the lib's Vue 3 major exists.

### 7. Enforcement / non-negotiables

- The Vue 3 major **MUST NOT** publish under `latest` or `beta` until the
  fleet has crossed.
- Pinia **MUST NOT** float to 3.x/4.x mid-migration (drops Vue 2, strands
  laggards).
- The 3 renderer `Vue.extend`/`_Ctor` sites and the provide/inject
  reactivity **MUST** be live-verified in the styleguide, not signed off on
  green unit tests (they were live bug-fixes; tests pass while behaviour
  regresses).

## Consequences

**Positive**

- Vue 2.7 EOL is retired; the fleet is back on a supported runtime with
  security updates.
- The modern canvas ecosystem opens up — `CnGraphCanvas` can eventually be
  replaced by a maintained library (Vue Flow) instead of hand-rolled, and
  the flow-builder (ADR-065) gets n8n's actual stack.
- One migration, one lib, one coordinated cutover — not 21 uncoordinated
  ones.

**Negative / costs**

- This is a **months-long, fleet-coordinated migration**, not a weekend. It
  is gated on one library and cannot be parallelised across apps until that
  library ships.
- The v9 `v-model` unification touches every consumer's use of ~20 NC
  components; a missed `value`→`modelValue` silently no-ops.
- ESM-only (v9) breaks any `require()`/CJS assumption in consumer webpack
  configs — a fleet-wide sweep that must land in lockstep with the major.
- There is **no official `@nextcloud/vue` v9 migration guide** beyond the
  9.0.0 release notes; the first app migration is discovery work that
  becomes the template for the other 20.

**Neutral**

- The flow-builder motivates this but does not alone justify it — the
  justification is EOL + the whole ecosystem. Vue 3 is infrastructure, not a
  feature.

## Verification

- The lib's Vue 3 build is proven by the styleguide rendering all 329
  components live under Vue 3 — not by a green Vitest run (see the renderer
  traps).
- `CnGraphCanvas` already builds and runs on Vue 3 (2026-07-18), which
  establishes the build-toolchain and reactivity path end-to-end on a real
  component.
- Each app's cutover is verified by a live UI pass on its NC server version,
  not by a successful build alone (v9 guarantees visual compat only on
  NC 32+).

## Outcome (2026-08-04)

**The migration is done.** This ADR is being landed after the fact, so it is
recorded here as a completed decision rather than a plan. Every figure below was
read from `origin/development` (or `origin/main` where that is the app's default
branch) and from `npm view @conduction/nextcloud-vue dist-tags` — not from local
checkouts, several of which are still parked on stale Vue-2 branches and would
have given the opposite answer.

### All 21 apps are across

| nc-vue version on the default branch | apps | count |
| --- | --- | --- |
| `3.0.0-vue3.4` | decidesk, docudesk, doriath, hrmq, larpingapp, nextcloud-app-template, nldesign, openconnector, openregister, petstore, pipelinq, portaliq, procest, scholiq, shillinq, softwarecatalog | 16 |
| `3.0.0-vue3.2` | openbuild, opencatalogi, planix, zaakafhandelapp | 4 |
| `2.1.0-vue3.17` | hermiq | 1 |

Not one app is left on the Vue 2.7 `1.0.0-beta.*` line. hermiq trails on an
older Vue 3 major rather than on Vue 2; the two `3.0.0-vue3.2` cohorts are one
patch release behind. Both are version skew inside the Vue 3 line, not an
unfinished migration.

### What the ADR got right

- **Decision 1 (lib-first) was the correct read, and it was binding.** Nothing
  crossed until `@conduction/nextcloud-vue` shipped its Vue 3 line. The three
  "blocking facts" held exactly as stated.
- **Decision 2's dist-tag rule held, and it was the load-bearing part.** The
  Vue 3 line publishes under `vue3` (now `3.0.0-vue3.5`). `latest` and `beta`
  still point at Vue 2 builds — the fleet was never broken by a mis-tagged
  publish, which was the specific failure Decision 2 and Decision 7 existed to
  prevent.
- **Decision 4 held.** No consumer was forced onto Vite; the apps still build
  with webpack.
- **Decision 6's "gated on v9" caveat was right and was worth writing down.**
  The `.sync` codemod did run with the v9 rebase rather than ahead of it.
- **`vue-frag` is gone** from the library's dependencies, and the three
  `Vue.extend`/`_Ctor` sites the ADR singled out survive only as explanatory
  comments — there is no live `Vue.extend` call left in them.

### What it got wrong, or where reality diverged

- **The version numbering prediction was wrong.** Decision 2 called for
  `2.0.0-alpha.*`. The Vue 3 line actually ran as `2.0.x` and is now
  `3.0.0-vue3.x`. The dist-tag is what mattered and that was right; the
  numbering was not, and the library's own major number now collides
  conceptually with the "nc-vue 3.0" manifest milestone that ADR-065 Decision 5
  went out of its way to warn was *not* Vue 3. It now is.
- **Decision 5's move to Vitest did not happen.** `origin/feat/vue-3` still
  carries `jest@^29.7.0` in `devDependencies` and has **no `vitest` dependency
  at all**. The ESM-vs-CJS argument that motivated the switch was not wrong; the
  work simply was not done. This is an open item, not a silent reversal.
- **The parallel-major straddle has effectively ended, but the tags have not
  caught up.** Decision 2 assumed the Vue 2.7 line would "keep shipping to the
  21 apps in production" for the duration. It ships to none of them now.
  Meanwhile `latest` still resolves to `1.0.0-beta.3` — an old Vue 2 build, and
  not even the newest one on that line (`beta` is at `1.0.0-beta.228`). A new
  consumer running a bare `npm i @conduction/nextcloud-vue` today gets Vue 2.
  **That is a live footgun and should be fixed separately from this ADR.**
- **`@vue/compat` is still a devDependency** (`^3.5.13`). Decision 3 said to
  remove it "before the stable Vue 3 major". The line is still prerelease-tagged
  (`3.0.0-vue3.x`), so this is not yet a broken promise — but it is the
  condition to check before anything is published as a stable `3.0.0`.
- **Pinia** sits at `^2.1.7` in devDependencies with a peer range of
  `^2.0.0 || ^3.0.0`, rather than the `^2.3` pin Decision 5 asked for. With the
  straddle over, the widened peer range is now the right shape; the pin simply
  became moot rather than being honoured.

### Open items carried forward

1. Convert the library's test harness to Vitest (Decision 5) — not started.
2. Remove `@vue/compat` before publishing a stable `3.0.0` (Decision 3).
3. Repoint the `latest` dist-tag, which currently serves Vue 2 `1.0.0-beta.3`.
4. Bring hermiq (`2.1.0-vue3.17`) and the four `3.0.0-vue3.2` apps onto the
   current line.

## Related

- [ADR-065](adr-065-flow-engine-and-canvas.md) — the flow engine + canvas
  whose canvas need is the forcing function for this migration.
- [ADR-022](adr-022-apps-consume-or-abstractions.md) — apps consume shared
  abstractions; the same coupling that makes the lib a gate here.
- `@conduction/nextcloud-vue` openspec change `vue-3-migration` — the lib's
  execution plan (proposal / design / tasks) implementing this ADR.
- Nextcloud's own v8 (Vue 2) / v9 (Vue 3) parallel-major release model is
  the reference for Decision 2.
