---
name: stale-node-modules-green-build-broken-app
description: "A node_modules drifted from package-lock produces a GREEN build of a dead app, and CI structurally cannot see it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 60020fbd-1857-414e-a0ef-142f80c269a8
  modified: 2026-08-16T01:20:51.485Z
  hub: hub_platform
  visibility: public
---

**A `node_modules` that disagrees with `package-lock.json` compiles clean and ships a dead app.**
Found 2026-08-15: eight checkouts had **`vue-router@3.6.5`** — the `legacy`, Vue 2 line —
installed while their lockfiles pinned `4.6.4`. Every symptom was silent:

- webpack: **zero errors, zero warnings**
- bundle threw `createWebHashHistory is not a function` at module-evaluation, so `app.mount()`
  never ran
- page rendered as **bare Nextcloud chrome**, mount div present and empty, **zero console errors**
  (production builds strip Vue's mount warnings)

Eight app pages dead this way: opencatalogi, pipelinq, docudesk, softwarecatalog, portaliq,
decidesk, larpingapp, shillinq. **CI never saw it and never could — CI runs `npm ci`, which
installs the lockfile by definition.** The divergence only exists on a dev machine. Fix = `npm ci`;
`npm install` will NOT repair it (keeps an already-present version, and skips postinstall for
packages already there — pipelinq's own build error says exactly this about vue-demi's shim).

🔑🔥🔥🔥 **A REBUILD DOES NOT CHANGE NEXTCLOUD'S `?v=`.** After rebuilding, the browser re-ran the
OLD bundle: `decodedBodySize` 7,381,579 vs 7,427,030 on disk, `transferSize: 0`. I concluded "this
bug is pre-existing, not mine" **off stale bytes** — and it was wrong. ⚠️ `occ config:app:set core
cachebuster` did **NOT** move `?v=` either. Only a CDP `Network.clearBrowserCache` +
`setCacheDisabled` did. **Clear cache before believing any post-rebuild measurement.**

🔴🔥🔥 **`npm ls` is the WRONG instrument** — it validates against package.json **ranges**, so it
also flags every unrelated peer/dev drift: measured **10–14 "invalid" per healthy app**. A gate that
always fires gets ignored, and its silence is later read as a pass. **Compare against the LOCKFILE**:
"what I build here is what CI builds". Gate written + controls both ways (fails on forced 3.6.5,
silent after `npm ci`) → larpingapp#329, ADR-090.

🔴🔥🔥 **The communal core was at SIX versions while declared+locked were UNIFORM.** All 17 apps
declared and locked `@conduction/nextcloud-vue@2.2.0-vue3.16`; installed were `-vue3.3`, `.6`, `.9`,
`.10`, `.16` and **`3.0.0-vue3.2`, which 404s on npm — never published**. Governance perfect on
paper, wrong on disk. Aligned all 18 → gate went 6 FAIL → **17 PASS / 0 FAIL**.

🔴🔥🔥 **`USE_LOCAL_LIB` has OPPOSITE POLARITY across the fleet** — opt-in (`=== 'true'`) in 3 apps,
opt-**out** (`!== 'false'`) in 8. Unset (its normal state) those 8 build the sibling
`../nextcloud-vue` checkout, which is **2.0.5, the Vue 2 line, on a feature branch** → 13 vue-demi
errors `export 'default' (imported as 'Vue') was not found`. **The guard could not catch it: it
tested `startsWith('2.')` / `major < 2`, but BOTH lines are major 2** (Vue 2 `2.0.5`, Vue 3
`2.2.0-vue3.16`). Test the **`-vue3.` marker**, never the major → softwarecatalog#517.

⚠️ nc-vue dist-tags (2026-08-15): `latest` = **2.3.0**, `vue3` = **2.2.0-vue3.21**, `beta` =
2.3.0-beta.1. The fleet pins `-vue3.16`, five behind. (Supersedes the older note that `latest` was
`1.0.0-beta.3`.)

🔴🔥🔥 **THE ROLLOUT WAS INCOMPLETE, AND I ONLY FOUND OUT BECAUSE A BUILD BROKE** (2026-08-16).
I fixed the guard in 8 apps and moved on. Auditing all 18 a day later: **4 still opt-OUT**
(procest, larpingapp, zaakafhandelapp; hermiq reads opt-out but is safe — it also requires an
explicit `LOCAL_LIB_PATH`) and **3 opt-in with a check that could not fire** (opencatalogi,
pipelinq, shillinq). 🔑 **audit the whole fleet for the pattern, don't fix the list you happen to
be holding.**

🔴🔥🔥 **A SILENT WRONG-LIB BUILD IS THE USUAL SYMPTOM — BUT IT CAN ALSO JUST NOT BUILD.**
procest failed outright: `Can't resolve 'stream' in .../node_modules/sax/lib`. Compiling the
sibling's SOURCE drags in the SIBLING's dependency graph, which wants node core polyfills the app
never configured (procest's `resolve.fallback` stubs `path` and nothing else). The same command
with the sibling disabled succeeded — that contrast is what identified the cause.

🔑🔥🔥 **THREE VERSION CHECKS, THREE WAYS TO ASK THE WRONG QUESTION** — all three passed the
2.0.5 Vue 2 sibling into apps declaring `^2.3.0`:
- `localMajor < 2` (opencatalogi, shillinq) and `localMajor !== wantedMajor` (larpingapp,
  zaakafhandelapp) — **both nc-vue lines are major 2**, so `2 < 2` and `2 !== 2` are both false
- `peerDependencies.vue` matches `3.` (pipelinq) — the sibling declares `vue: ^3.5.0`. It **IS**
  a Vue 3 library. **"On the Vue 3 line" and "the version this app asked for" are different
  properties, and only the second is safe to alias in.**
✅ The one check that works is `semver.satisfies(siblingVersion, declaredRange)`, failing CLOSED.
⚠️ Prefer **warn + fall back** over `throw`: refusing the sibling yields a complete build against
the pinned npm package, so a throw converts a safe fallback into a broken build (larpingapp and
pipelinq both threw).

Related: [[dashboard-widget-script-loading]] · [[no-config-resolution-on-app-load]]
- 🔴🔥🔥🔥 **A `node_modules` drifted from the LOCK compiles CLEAN and ships a DEAD app** — 0 build errors, 0 console errors, page = bare chrome. **CI structurally cannot see it — CI runs `npm ci`.**
- 🔴🔥🔥 **`npm ls` = WRONG instrument** (validates RANGES) — compare to the **LOCKFILE**. 🔴 **`USE_LOCAL_LIB` opposite polarity** in 3 vs 8 apps.
