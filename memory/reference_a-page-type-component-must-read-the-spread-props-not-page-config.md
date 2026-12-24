---
name: a-page-type-component-must-read-the-spread-props-not-page-config
description: "CnPageRenderer spreads a manifest page's config keys as top-level props and never passes a `page` object, so a page-type component reading page.config renders empty for every consumer"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4bc11a8-d60c-4c82-9983-c63a78e41fd0
  modified: 2026-09-02T09:31:42.023Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`CnPageRenderer.resolvedProps()` returns `{ ...topLevel, ...normalizedConfig,
...params }` — it **spreads the manifest page's `config` keys as top-level
props** and does NOT pass a `page` object. A page-type component that declares
`props: { page }` and reads `this.page.config.<x>` therefore gets `{}` forever
and renders its empty state, for every app, silently.

`CnReportsPage` shipped exactly that (nextcloud-vue#920, fixed in **2.30.0**):
pipelinq's Reports page rendered blank from the day #1691 introduced it. The
contract is visible in the contrast — **CnIndexPage declares 96 props** because
it reads the spread; CnReportsPage declared two.

**The tell that separates "did not mount" from "mounted empty":** most page
types render an empty-state marker. Probe for BOTH — `cn-reports-empty` present
with `cn-report-card` at 0 means the component mounted and its data was empty,
which points at the prop contract, not at routing or a missing chunk.

⚠️ **Three instruments lied on the way to this, all in one sitting** — see
[[i-measured-the-wrong-version-three-times]]:

1. **Stale `node_modules`.** `npm ci` ran hours earlier; development had since
   bumped the lockfile. Installed 2.27.2 against a lockfile pinning 2.29.0, so
   "the page type is not implemented" was measured against the wrong library.
   Re-run `npm ci` after every `git checkout` of a moved branch.
2. **A `page.route` bundle override that missed `?v=` query strings.** The glob
   `**/js/*.js` does not match `...js?v=abc`, so lazy chunks fell through to the
   deployed build and threw `ChunkLoadError` — an artefact of the instrument.
   Use `*.js*`. See [[verify-a-fix-against-the-shared-container-without-touching-it]].
3. **A stale CI log.** The failure list came from a branch cut before other
   sessions' fixes landed; the real number was 4 failures, not 44.

**A bare `Test timeout` with NO assertion error is a budget problem, not a
broken page.** After the bump these same tests still failed — but the shape
changed from `toHaveCount received 0` to a plain 60s timeout, which is what
"the cards render now, the test is just slow" looks like. `openApp()` plus a
navigation plus a `defineAsyncComponent` chunk does not fit 60s.
Same class as the openregister route sweep in
[[a-spa-catch-all-registers-before-resources-however-last-it-looks]]'s session.

**And search first**: three times in one night another session had already done
the work (nextcloud-vue#920, pipelinq#1706/#1711 for the export specs, and the
2.30.0 release itself). See [[check-for-a-parallel-fix-before-building-one]].
