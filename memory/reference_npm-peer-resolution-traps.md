---
name: npm-peer-resolution-traps
description: "--legacy-peer-deps UNINSTALLS peers (faking 49 failures), npm reports one ERESOLVE at a time, and two peers with disjoint ranges deadlock instead of chaining"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-30T08:22:11.502Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Three traps, all hit on 2026-08-27 proving whether `@conduction/nextcloud-vue`
could accept gridstack 13.

## 1. 🔴🔥`--legacy-peer-deps` REMOVES PEER PACKAGES, so it invalidates any A/B

To swap one dependency and re-test, I ran
`npm install gridstack@13.2.0 --no-save --legacy-peer-deps`. That flag tells npm
**not to install peerDependencies at all**, so it *uninstalled*
`@nextcloud/initial-state` — a peer unrelated to gridstack. Result: **49 suites
failed to load**, and I was one step from reporting "gridstack 13 breaks
nextcloud-vue". The 86 identical errors all read
`Cannot find module '@nextcloud/initial-state'` — **not one mentioned
gridstack**, which is the tell.

🔑**Use `--force`, not `--legacy-peer-deps`,** to override a peer conflict while
keeping peers installed. Verify the swap explicitly before believing the run:

    node_modules/<pkg>/package.json version == what you asked for   AND
    the peers you did not touch are still on disk

With an intact tree: gridstack 12.6.0 and 13.2.0 both gave build rc=0 and
**567 suites / 6752 tests passed**, identical. Shipped as nextcloud-vue#801.

⚠️Also: `npm install X@V` **writes V into package.json** even with `--no-save`
absent — I later read `^13.2.0` out of package.json and briefly believed
`development` already carried the fix. `git diff package.json` before concluding
anything about what a branch declares.

## 2. 🔴🔥npm REPORTS ONE `ERESOLVE` AT A TIME — satisfying it reveals the next

Fixing the gridstack peer did **not** make pipelinq installable. Behind it sat
four more layers, identical across pipelinq/shillinq/hermiq:

    gridstack                        13.2.0 vs ^12.0.0   @conduction/nextcloud-vue@2.19.0
    stylelint-config-recommended-vue  2.0.0 vs ^1.6.1    @nextcloud/stylelint-config@3.2.2
    postcss-html                      2.0.0 vs ^1.0.0    stylelint-config-recommended-vue@1.6.1
    @babel/core                       8.0.1 vs ^7.22.9   @nextcloud/webpack-vue-config@7.0.4
    @babel/preset-env                 8.0.2 -- demands @babel/core ^8.0.0

🔑**Never report "X is the blocker" from one ERESOLVE.** Peel the chain to a
clean resolve before claiming a fix unblocks anything.

## 3. 🔴🔥TWO PEERS WITH DISJOINT RANGES DEADLOCK — the peeler OSCILLATES

`@babel/preset-env@8` needs `@babel/core ^8.0.0`; `@nextcloud/webpack-vue-config@7.0.4`
needs `^7.22.9`. My peeling loop applied whichever demand npm printed last and
flip-flopped `^7.22.9 ↔ ^8.0.0` for all 25 iterations, printing **nothing** —
it looked like a hang, not a finding.

🔑**Track packages already pinned; a second, different demand for the same
package is a MUTUAL CONFLICT, not another layer.** Report it and stop.
🔑Consequence: **the babel-8 dependabot PRs can never land individually** —
`@babel/core` and `@babel/preset-env` must move together, and cannot move at all
until `@nextcloud/webpack-vue-config` does.

## 4. Why CI never saw any of it

The quality suites install with `--legacy-peer-deps`, which accepts a tree only
npm-with-an-existing-lock can produce. **A bare `npm install` is the only step
that sees this class of break**, and almost no suite runs one. Four fleet apps —
pipelinq, shillinq, hermiq, humaniq — could not `npm install` on `development`
while every check was green. Same shape as the earlier portaliq#255 and
humaniq#93 breaks.

🔑Always run `development` itself as a **control** before blaming a PR: I
measured 17 of 26 dependabot PRs "failing" and the control showed 4 of 6 repos
were **already broken without them**.

## 5. 2026-08-30: the prediction in §3 came true, and a WRONG npm MAJOR faked a control

The babel-8 and stylelint-config-html-2 PRs were merged into buildiq
`development` anyway (#506, #504, 08:05 UTC). Both carry exactly the
unresolvable peers named above, so `npm ci` on `development` began failing
`ERESOLVE`, taking every frontend job with it. `beta`/`main` were untouched.
Reverted in buildiq#554 back to `@babel/core ^7.26.9` / `stylelint-config-html ^1.1.0`.

Re-verified against the registry rather than from an error message — all three
caps are still upstream and still latest:

    @nextcloud/webpack-vue-config@7.0.4 (latest)  peers @babel/core   ^7.22.9
    stylelint-config-html@2.0.0                   peers postcss-html  ^2.0.0
    @typescript-eslint/parser@8.68.0              peers typescript    >=4.8.4 <6.1.0

🔑`npm view <pkg>@<ver> peerDependencies` settles "is this blocked upstream or
by us" in one call, with no clone. Do that BEFORE cloning anything.

⚠️**Running the wrong npm MAJOR invalidates the control in §4.** This repo
requires npm `^11`; npm 10 against it fails with **`EUSAGE`, not `ERESOLVE`** —
on `development` too. Read naively that says "development is already broken",
the exact false "pre-existing" §4 warns about. Under `npx npm@11`,
`development` was clean and each PR branch reproduced CI's `ERESOLVE` verbatim.
🔑Check `node -v` / `npm -v` against `engines` before trusting ANY install result.

⚠️And the mirror of §4: for THIS class, `npm install` exits **0** and leaves an
invalid tree, while `npm ci` — what CI runs — is the one that reports it. So
neither command is universally the honest one: **match the command to what CI
actually runs**, and say which you used.

See [[merging-nextcloud-vue-to-development-does-not-release-it]] and
[[removing-an-npm-override-does-not-downgrade-the-lock]].
