---
name: a-borrowed-node-modules-fabricates-a-defect
description: Symlinking a sibling checkout's node_modules gives a different nc-vue version and invented an "empty Reports page" defect that did not exist.
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

Symlinking `node_modules` from a sibling workspace checkout into a fresh clone
is a fast way to get `eslint`/`prettier`/`playwright --list` working. It is
**not safe for building or running**, because the sibling is on its own branch
with its own lockfile.

Measured 2026-09-03: keepiq declares `@conduction/nextcloud-vue: ^2.32.0`; the
borrowed `doriath` checkout had **2.27.2** installed. Built and deployed with
that, keepiq's `/reports` rendered *"This page is empty — Open the Buildiq
editor to start adding content to this page."* — because 2.27.2 does not know
the `reports` page type, so `CnPageRenderer` fell through to its placeholder.

I reported that as a shipped product defect. It was not. `npm ci` in the clone
installed 2.32.0, and the page rendered correctly and all 5 specs passed.

🔑 **Borrowed `node_modules` is for LINTING only.** Anything that builds or
executes needs `npm ci` in the clone itself. Verify with
`node -p "require('./node_modules/<pkg>/package.json').version"` and compare it
to what `package.json` declares.

⚠️ A missing page type degrades to an EMPTY PAGE, not an error — the same
silent-no-op shape as [[a-page-type-component-must-read-the-spread-props-not-page-config]] and [[a-registry-normaliser-drops-any-key-not-in-its-list]]. An empty
render is evidence of a version floor at least as often as it is a bug.

Related: nc-vue version floors matter per app — `type: "store"` (CnStorePage)
needs ≥ 2.35.x, and most fleet apps still pin ^2.31.1.

## It happened again, and it is not one clone — 2026-09-05

Same symptom, same version, different app: humaniq's `/reports` rendered the
same *"This page is empty"* placeholder, and I again read it as a product
defect before checking the version. humaniq declares `^2.36.1`; the clone had
**2.27.2**. `npm ci` installed 2.36.2 and the page rendered.

The new part is the scale. Checking declared-vs-installed across the eight
clones I was about to run e2e from, **six did not satisfy their own range**:

| clone | declared | installed |
|---|---|---|
| humaniq | ^2.36.1 | 2.27.2 |
| stackiq | ^2.37.0 | 2.27.2 |
| decidiq | ^2.37.0 | 2.27.2 |
| opencatalogi | ^2.36.1 | 2.31.1 |
| openregister | ^2.36.4 | 2.35.1 |
| planninq | ^2.37.0 | 2.36.2 |
| dossiq | pinned 2.36.1 tgz | 2.36.1 ✅ |
| pipelinq | ^2.37.0 | 2.37.0 ✅ |

🔑 **Check the whole set BEFORE the e2e run, not after the first weird
failure.** A fleet e2e sweep off drifted clones does not produce a list of
defects, it produces a list of version floors wearing defect costumes — and
they are indistinguishable from real findings in the log. One line does it:
compare `package.json`'s range to
`node_modules/@conduction/nextcloud-vue/package.json`'s `version` for every
clone, and `npm ci` the ones that differ.

⚠️ The build is the trap, not the clone. `npm run build` succeeds happily
against the stale library and the bundle deploys clean, so nothing between the
wrong version and the fabricated defect ever fails.

See also [[a-borrowed-node-modules-fabricates-a-defect]] above and [[a-nav-groups-children-ignored-their-order]], which is the same
lesson from the other direction: the local nc-vue checkout is not what apps run.
