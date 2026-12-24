---
name: eslint-src-never-linted-tests-and-scripts
description: "The fleet's lint script was `eslint src`, hiding ~3,900 errors in tests/ and scripts/; two config defects caused most of them."
metadata:
  node_type: memory
  type: reference
  originSessionId: 72b7dfd3-103d-4c12-a467-30c0343465d0
  modified: 2026-09-01T09:48:17.807Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

**Every fleet app's `lint` script was `eslint src`, so `tests/` and `scripts/` were never linted at all.** Measured 2026-09-01 across 15 apps: **~3,900 errors**, none of which any CI leg had ever shown. Widened to `eslint src tests scripts`.

🔑 **Most of it was the CONFIG, not the code.** Two defects were in *every* app's `eslint.config.mjs`:

1. **No `scripts/**` block.** These are CommonJS Node CLI checkers, and flat config defaults every `.js` to ESM with browser-ish globals, so eslint reads the CommonJS wrapper itself as undefined identifiers (`require`, `process`, `__dirname`, `__filename`, `module` — 52 of opencatalogi's 233). Declare the environment; do NOT switch `no-undef` off, because it is the rule that catches a real typo. `scripts/**/*.mjs` needs its OWN block: it is genuinely ESM and must keep the default `sourceType` while still getting Node globals.

2. **The tests block set the CORE `no-unused-vars` on `tests/**/*.ts`.** v9 deliberately turns that off for `.ts` in favour of `@typescript-eslint/no-unused-vars`, and the core rule is not TS-aware: it reads parameter names inside a function TYPE as bindings, so `t?: (app: string, key: string) => string` reports `app` and `key` unused, and every unused `catch (e)` reports TWICE. Split it: `.js`/`.mjs` on the core rule, `.ts`/`.tsx` on the TS one.

⚠️ **An inline `eslint-disable` naming an unregistered plugin is ITSELF an error** — "Definition for rule 'n/shebang' was not found". `eslint-plugin-n` and `playwright` are no longer registered for these files under eslint 10 + @nextcloud/eslint-config 9, so old `/* eslint-disable n/... */` headers report. Delete them; do NOT add `n/*: 'off'` to the config to compensate, which is equally inert (measured both ways: 0 findings either way).

🔴 **larpinq's config had NO `ignores` on its jsdoc block, so `eslint tests` ABORTED**: "could not find plugin 'jsdoc'", linting nothing. `eslint src` stayed green throughout because it never reached a test file. A widened lint script is how you find this.

🔑 **Traps when fixing at scale:**
- 🔴🔥 **`--fix` REWRITES `var mock*` TO let/const AND BREAKS HOISTED `jest.mock` FACTORIES.** A factory is hoisted above every declaration and may only close over `mock`-prefixed names; `var` hoists and initialises to undefined so the factory can read it, while let/const sit in the temporal dead zone and THROW. nextcloud-vue 2026-09-10: 18 rewritten, two suites then failed to LOAD with `ReferenceError: Cannot access 'mockBusHandlers' before initialization`, the other 16 latent. **A suite that cannot LOAD reports ZERO failing tests**, so the run said `7878 passed` while 42 tests had stopped existing — compare the TOTAL against the baseline, not the failure count. Set `no-var: 'off'` for test files.
- 🔴 **`--fix` REPAIRS DELIBERATELY-INVALID FIXTURES.** `tests/eslint/preset.spec.js` *lints* fixture files to prove the shipped preset still flags Vue-2 idioms; --fix removed the `.sync` binding and `slot=` attribute, so the preset had nothing to report and five assertions went green-to-red. Put such fixtures in `ignores`: linting a fixture that exists to fail linting is a category error, and the fixer makes it destructive.
- 🔑 **Three rules report the jest IDIOM, not a defect**, and belong in a `tests/**` override with the reason: `import/first` (a spec puts `jest.mock()` above its imports on purpose, and the rule's fixer MOVES THE IMPORTS UP past the declarations the factory needs), `n/no-missing-require` (peer deps are legitimately absent from the package's own tree), and `promise/param-names` (the deferred-promise idiom captures the resolver, and where the capture variable is itself `resolve` the "fix" yields `new Promise((resolve) => { resolve = resolve })`, which HANGS rather than fails).
- Dropping an unused binding whose RHS is `await`ed skips the side effect. Keep the call, drop only the binding. But if the previous line ends `.first()` and the remainder starts `(`, **ASI joins them into a CALL** — a runtime TypeError, not a no-op. Delete the whole statement instead.
- `eslint --fix` **deletes an unused disable directive**, so a MISPOSITIONED one silently disappears and leaves orphaned comment lines. The directive must be the LAST line before the code.
- `eslint --fix` and prettier disagree; prettier has jurisdiction (`eslint-config-prettier` is loaded last). Run prettier after, then re-run eslint.
- U+200B in `**​/api-direct/**` inside a block comment is LOAD-BEARING: it stops `*/` closing the comment. Use `no-irregular-whitespace: [error, {skipComments: true}]`, never delete the character.

🔴🔥 **A PLAYWRIGHT CALLBACK'S DESTRUCTURING IS A FIXTURE REQUEST, NOT A BINDING LIST.** Renaming an unused `page`/`request`/`context` to `_page` to satisfy `no-unused-vars` asks for a fixture that does not exist, and the WHOLE FILE fails to load: portaliq collected **zero tests**. Rename the binding, keep the key: `{ page: _page }`. `no-empty-pattern` is wrong there too, because Playwright REQUIRES the first argument to BE a destructuring pattern ("First argument must use the object destructuring pattern"), so `({}, testInfo)` is how a callback says it needs no fixtures.

🔑 **`eslint` AND `prettier` WERE GREEN THROUGHOUT. A green linter says nothing about whether the suite still LOADS.** The cheap check that does is `npx playwright test --list`, which parses every spec without running one. Run it after ANY mechanical edit to test files. CI found this before I did, via a `development` push going red where the previous push was green.

🔴 **MEASURE WITH THE COMMAND CI RUNS, NOT A NARROWER ONE YOU COMPOSED.** I verified each app with `npx eslint tests scripts` and called 14 of them clean. CI runs `npm run lint`, which is `eslint src tests scripts`, and keepiq went red with 6 errors my check had never looked for. The narrower instrument agreed with me on every app, which is exactly why it was worth distrusting. Re-running the real command found the one that differed.

Related: [[a-mispositioned-eslint-disable-hid-an-xss]] · [[a-writer-that-reserialises-reformats-the-whole-file]] · [[fixing-one-instance-of-a-defect-class]]
