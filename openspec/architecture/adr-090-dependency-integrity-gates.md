# ADR-090: A Build May Not Start From A Tree That Disagrees With Its Lockfile

## Status
Proposed

## Date
2026-08-15 (fleet dependency-drift incident)

## Context

On 2026-08-15 eight app checkouts were found with `vue-router@3.6.5` installed —
the `legacy` dist-tag, the **Vue 2** line — while their lockfiles pinned `4.6.4`.

Every consequence of that was silent:

- **webpack compiled with zero errors and zero warnings.** The build was green.
- The bundle threw `createWebHashHistory is not a function` at module-evaluation
  time, so `app.mount()` never ran.
- The page rendered as bare Nextcloud chrome with the mount element present and
  empty. **Zero console errors**, because production builds strip Vue's
  mount warnings.
- Eight app pages — opencatalogi, pipelinq, docudesk, softwarecatalog, portaliq,
  decidesk, larpingapp, shillinq — were dead in exactly this way.

**CI never saw any of it**, and structurally never could: CI runs `npm ci`, which
installs the lockfile by definition. The divergence exists only on a developer
machine, and a bundle built there is a green build of broken code.

The same class of drift was then found in the communal core itself: all 17 apps
declare and lock `@conduction/nextcloud-vue@2.2.0-vue3.16`, while six machines had
`-vue3.3`, `-vue3.6`, `-vue3.9`, `-vue3.10` or `3.0.0-vue3.2` installed. That last
version **404s on npm** — it was never published, so that checkout was building
against a library nobody else can obtain.

### Why `npm ls` is not the instrument

`npm ls` validates the tree against `package.json` **ranges**, so it also flags
every unrelated peer and dev drift. Measured on this fleet it reported **10–14
"invalid" entries per otherwise-healthy app**. A gate that fires on every run is a
gate that gets ignored, and a gate that gets ignored is worse than none, because
its silence is later mistaken for a pass.

The precise invariant is narrower: **what I build here is what CI builds.** That
compares the installed tree to the *lockfile*, not to the ranges.

### A second, adjacent failure

`USE_LOCAL_LIB` selects the sibling `../nextcloud-vue` checkout over the published
package. Its polarity is **inconsistent across the fleet**: opt-*in*
(`=== 'true'`) in 3 apps, opt-*out* (`!== 'false'`) in 8. With the variable unset —
its normal state — those 8 build against the local checkout, which is `2.0.5`, the
**Vue 2 line**, on a feature branch. Four of them failed to build for exactly this
reason during the incident.

The guard meant to prevent this refuses `localMajor < 2`. The Vue 2 line is
`2.0.5` and the Vue 3 line is `2.2.0-vue3.16` — **both are major 2**, so the guard
passes the wrong library straight through. It was written when the local checkout
was `1.0.0-beta.3` and silently stopped working when that moved.

## Decision

1. **Every app MUST run a `lockfile-matches-install` check as a `prebuild`
   step.** It compares each top-level entry in `package-lock.json` against the
   version actually installed in `node_modules`, fails on any **runtime**
   dependency mismatch, and reports dev-dependency drift without failing. The
   remedy it prints is `npm ci`, explicitly noting that `npm install` will **not**
   repair the tree — it keeps an already-present version and skips postinstall for
   packages already there.

2. **The check runs where the damage happens.** It is a local build hook, not a CI
   job. Adding it to CI alone would satisfy nothing, since CI installs from the
   lockfile anyway.

3. **`USE_LOCAL_LIB` MUST have one polarity fleet-wide, and it MUST be opt-in.**
   Defaulting to a developer's working checkout is the wrong default for a build
   that can ship.

4. **A local-lib guard MUST test the `-vue3` marker, never the semver major**,
   because both lines share major 2.

## Consequences

- Developers hit an explicit failure with a one-line remedy instead of shipping a
  bundle that compiles clean and dies at mount. The failure is loud and early.
- `npm ci` is slower than `npm install`. That cost is the point: it is the only
  command that makes the tree match the lockfile.
- A gate is only as good as its controls. This one was validated in both
  directions before adoption — it fails on a deliberately drifted tree and goes
  quiet after `npm ci` — and both controls should be kept as fixtures, because a
  check that cannot be shown to fail has not been shown to work.
- Nested copies (`node_modules/x/node_modules/y`) are deliberately ignored: those
  are npm's own conflict resolution and are expected to differ from the top level.
