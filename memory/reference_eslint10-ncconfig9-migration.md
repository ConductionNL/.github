---
name: eslint10-ncconfig9-migration
description: "eslint 10 + @nextcloud/eslint-config@9 migration — the peer-dep trap that silently unlinted every .vue file, the Node 22.14 floor, and the working recipe"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-14T17:14:17.165Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

✅ **COMPLETE 2026-08-14 — all 18 repos MERGED** (17 apps + template; nldesign has no
JS). Shared workflows default to Node 22 (`.github#450`). Follow-ups filed:
**nc-vue#643** (peer range), **.github#455** (4 withheld autofixes),
**.github#456** (workflow never starts), **openregister#2491** (two generators).

## 🔴🔥🔥🔥 FOUR AUTOFIXES THAT CHANGE MEANING, NOT LAYOUT

The whole migration turned on this: `--fix` is not safe by default. Withhold at
`--fix` time only (`--rule '{"…":"off"}'`), keep the rule ON in the config, and let
`--suppress-all` record the violations as debt.

| rule | what it actually does | how it was caught |
|---|---|---|
| `@nextcloud/l10n-enforce-ellipsis` | `...`→`…` **inside a translatable string** = a new translation KEY; one string lived in **38 l10n files** | `test:l10n` red on branch, green on dev |
| `@nextcloud/l10n-non-breaking-space` | space→U+00A0 before `…`, same key problem, **invisible in a diff** | same checker, byte comparison |
| `@nextcloud/no-deprecated-library-props` | NcButton `type=`→`variant=` — correct, but changes **rendered DOM** | openbuild lost **10 tests**, 1375/1375 on dev |
| `vue/prefer-define-options` | moves `export default {…}` from a plain `<script>` into `defineOptions({…})` in `<script setup>` | **build fails**: compiler-sfc rejects `defineOptions({props})`; 20 components softwarecatalog, 15 docudesk |

🔑 **The l10n parity checkers were the only instrument that could see two of these.**
A lint autofix that edits the CONTENT of a translatable string is invisible to lint,
build, and unit tests alike.

🔑🔥 **Identical counts are not identical content.** Both branches reported the same
file count, the same distinct-key count and the same `en.json` size — and still
disagreed on pass/fail. The difference was **two bytes** inside one key, found only
by comparing the line as hex.

🔴🔥🔥 **I MEASURED MY OWN CHANGE AND CALLED IT THE BASELINE.** I reported "29
components already carry `defineOptions({ props })` and break on any fresh install
with vue ≥3.5.41" — filed it as the most urgent follow-up. **Wrong.** I counted while
my own `--fix` run was still applied. `development` has **zero `defineOptions(` calls
at all** in those three apps; they use `export default {…}` in a plain `<script>`,
which is valid and unaffected. Nothing was broken on any branch.
🔑 **A measurement taken while your own change is applied is a measurement of your
change.** Check out the baseline; do not measure the working tree.
⏳ What does stand: the rule's autofix *creates* the invalid shape, so it stays
withheld. Recorded debt = files the rule wants to convert (zaakafhandelapp 43,
softwarecatalog 20, docudesk 15); convert deliberately, never by `--fix`.

## 🔴🔥🔥 DECLARE TEST GLOBALS — DO NOT SUPPRESS THEM

Spec files living under `src/` get no framework globals, so `no-undef` reported
**1203 findings in openregister from 7 identifiers** (`expect`, `it`, `jest`,
`describe`…), ~1900 fleet-wide. Declaring them in `languageOptions.globals` removed
all of it. 🔑 Suppressing instead would have **buried every real `no-undef`** — the
rule that catches a typo'd identifier — under phantom ones.

## eslint BULK SUPPRESSIONS are the honest ratchet

`npx eslint src --suppress-all` writes `eslint-suppressions.json`. Rule severities
stay exactly as `@nextcloud/eslint-config` sets them, existing debt is counted per
file, `--prune-suppressions` shrinks it. ✅ Control: after suppressing, appending a
fresh `console.log` **still fails the run**. Fleet debt ≈ 5,700 findings recorded
(openregister 1273, procest 1044, opencatalogi 642).

## npm traps that blocked the install (in the order they appeared)

- **`peerOptional` still enforces the VERSION.** Optional means npm won't *install*
  the peer, not that a mismatch is accepted — nc-vue's `eslint ^8||^9` blocks a fresh
  resolve against eslint 10. Fix declaratively:
  `"overrides": { "@conduction/nextcloud-vue": { "eslint": "$eslint" } }` — no
  `--force`, no `--legacy-peer-deps`. ⚠️ **An existing lockfile hides it entirely**:
  `npm ci` does not re-resolve peers.
- **A hand-written delete-list keeps missing one.** `eslint-plugin-react` (peer caps
  eslint at ^9.7) in portaliq. Compute the set from package.json instead.
- **Stale `overrides` are worse than stale deps** — a top-level
  `"@typescript-eslint/utils": "^7.18.0"` forces v7 into `eslint-plugin-perfectionist`,
  whose code extends the `LegacyESLint` class eslint 10 removed → *Class extends value
  undefined*.
- **`rm package-lock.json` is not enough** — the previous `node_modules` still
  materialises the override you just deleted. Remove both.
- ⚠️ **A regenerated lock floats EVERYTHING**: vue 3.5.40→3.5.41 on docudesk, which is
  what surfaced the `defineOptions` break. Prefer preserving the lock.
- `eslint-webpack-plugin` must be `^6` (only that peers eslint ^10) and it blocks the
  install regardless of the lock, so bump it *before* the first attempt.

## 🔴🔥🔥 A WORKFLOW THAT NEVER RAN READS AS A GREEN PR

doriath and pipelinq PRs showed **4 green checks and no red** — all CodeQL. The
34-job quality workflow had not started at all. An empty commit did not fix it;
`workflow_dispatch` ran fine but **does not attach to the PR**. 🔑 Count the
`quality /` check runs; their absence is not success. (`gh pr checks` also
under-reported procest: 3 entries while the API showed 37 jobs.)

## Other measured traps

- **A `prebuild` hook rewrote a tracked file during verification.** openregister's
  `npm run build` regenerates `docs/features.json` (22 features → 5) and CI checks it
  with a *different* generator. Running the build as a check edited the repo.
- ⚠️ **`git stash` is a no-op once you have committed** — I "compared against
  development" twice and was really testing the branch both times. Check out the
  branch instead.
- **A stale merge base makes the coverage ratchet attribute development's PHP to your
  PR** — pipelinq: "adds 224 statements" while `git diff development...HEAD -- '*.php'`
  is **zero files**.
- The jsdoc override must carry **NC's own `ignores`** (`**/tests/**`, `**/*.spec.*`):
  v9 registers `jsdoc` only inside `nextcloud/documentation/*`, which ignore tests, so
  an unscoped `jsdoc/*` rule names an unregistered plugin and eslint refuses to run —
  it took out **all 12 files under tests/** while `src/` was fine.
- Resolving a conflict across a wholesale reformat: take **development's bytes** for
  every conflicted file, then re-run the formatter + autofix chain.

---

Pilot: **larpingapp #325, MERGED 2026-08-14** (3 commits). Recipe proven end to end.
Continues
[[nextcloud-alignment-2026-08-13]].

## 🔴🔥🔥🔥 A stale DIRECT dep starved a PEER and unlinted every .vue file

`@nextcloud/eslint-config@9` does **NOT** depend on `vue-eslint-parser` — it is a
**peer of `eslint-plugin-vue@10`** (`^10.3.0`), so the CONSUMER must supply it.
The app declared the whole eslint-8-era stack as **direct** deps
(`eslint-plugin-vue@^9`, `vue-eslint-parser@^9`, `@typescript-eslint/*@^7`,
`eslint-plugin-{import,jsdoc,n,promise}`, `eslint-config-standard`,
`@eslint/{js,eslintrc,config-helpers}`, `@vue/eslint-config-typescript`). Those
hoisted to the top of `node_modules` and left the nested plugin-vue@10 with
`vue-eslint-parser@9.4.3` — wrong major.

Effect: **`vue/base/setup-for-vue` supplied NO parser**, leaving
`typescript-eslint/base` as the ONLY one of 39 config objects that sets one — and
it also claims `**/*.vue`. Every `.vue` file was parsed as TypeScript:
`Parsing error: Expression expected`.

🔑🔥 **eslint reports a parse failure as ONE finding and lints nothing else in
that file.** 5 of 5 `.vue` files were effectively unchecked and it looked like a
small tidy-up. After the fix the problem count **ROSE 29 → 67**, because the parse
failures had been SUPPRESSING every finding in those files.

⚠️ **My first control was wrong and nearly closed the investigation.**
`recommended` alone on `App.vue` printed nothing → I read "clean". It was
**0 files linted**. Only `--format json` + `r.length` showed it. Same trap as
`[OK] No errors` on a zero-file run — **count the files, every time.**

⚠️ Diagnostic that named it: `--print-config <file>` and print
`languageOptions.parser`, plus dump which config objects set a parser:
`recommended.map(c => [c.name, c.languageOptions?.parser])`.

**Fix:** delete the stale direct deps; declare the two peers at the CORRECT major
— `vue-eslint-parser@^10.3.0` and `@typescript-eslint/parser@^8.67.0` (the second
because `vue-eslint-parser` requires it for `<script>` and cannot resolve a nested
copy). NC's own apps declare only `eslint` + `@nextcloud/eslint-config`.

## 🔴🔥🔥 Node 20 CANNOT run this stack — CI dies before linting one file

```
engines: @nextcloud/eslint-config@9  ^22.14 || ^24 || >=26
         eslint@10                   ^20.19.0 || ^22.13.0 || >=24
```
`dist/plugins/nextcloud/utils/lib-version-parser.js` imports **`findPackageJSON`
from `node:module`** — first present in **Node 22.14**. On the shared workflow's
default `node-version: "20"`:
`SyntaxError: The requested module 'node:module' does not provide an export named 'findPackageJSON'`.
⚠️ npm had already printed **`EBADENGINE` and continued** — the crash was the only
signal.

The shared `ConductionNL/.github` quality workflow **takes a `node-version` input**
(default `"20"`), so override per-app in the caller; no shared-workflow change
needed until the fleet moves. Set `.nvmrc` + `engines.node` to match, or a local
`nvm use` reproduces CI's failure.

✅ Control worth repeating: `docker run node:20-alpine npx eslint src` reproduced
CI's exact SyntaxError; `node:22-alpine` exited 0. **Same layer as CI, locally.**

## What v9 makes redundant, measured

`conductionVue3Fixes` + the `FlatCompat` bridge are **gone**. On a `.vue` file v9
resolves **682 rules**, with **21 of 21 `vue/no-deprecated-*` ON** (the preset's
entire purpose), and `vue/no-v-model-argument` / `vue/no-v-for-template-key` not
enabled at all — nothing left to disable.

## 🔥🔥 NC v9's house style is camelCase TEMPLATE ATTRIBUTES

`vue/attribute-hyphenation: [2,"never"]`, `vue/v-on-event-hyphenation:
[2,"never",{autofix:true}]` — `--fix` rewrote 18 attributes `app-id` → `appId`,
`@reimport-error` → `@reimportError`. **Verify with `--print-config` before
believing an autofix of this size.** Safe because Vue 3 resolves a camelCase
listener against a kebab-case emit and vice versa; `aria-`/`data-`/native
attributes are not touched.
⚠️ Check that `--fix` did not reorder **side-effect imports** — `perfectionist/
sort-imports` moves them, and CSS import order is cascade order. (Here the three
CSS imports kept their relative order; verified by reading the diff.)

## Rules to dispose of, and how

Policy — **stricter than Nextcloud is fine, DIFFERENT is not** — so fix code, not
rules. NC sets `no-console: [2,{}]` (no `console.error` allowance),
`no-unused-vars` `ignoreRestSiblings: false`, `caughtErrors: 'all'`.
- `console.error` → **`src/logger.js`** with `@nextcloud/logger`, as NC apps do.
  ⚠️ It touches `window` at module load (via `@nextcloud/auth` →
  `@nextcloud/browser-storage`), so a `environment: 'node'` vitest suite breaks —
  **alias it to a stub**, the pattern such configs already use for
  `@nextcloud/router`/`auth`.
- `const { children, ...leaf } = n` → explicit `delete leaf.children`.
- `catch (e)` unused → optional catch binding `catch {`.
- **`@stylistic/exp-list-style` → `'off'`, AFTER `eslint-config-prettier`** (which
  does not cover it). Its autofix writes `… : v,)` and prettier reformats it back —
  two tools on the same bytes. **`nextcloud/forms` disables exactly this rule**, so
  switching it off MATCHES Nextcloud rather than diverging.
- Do **not** adopt `eslint-plugin-prettier/recommended` (forms does): this fleet
  runs `prettier --check` as its own job, so it would report each defect twice.

Config must be **`.mjs`** (v9 is `"type":"module"`); making package.json ESM breaks
CommonJS `webpack.config.js` / `vitest.config.js` / `tests/validate-*.js`.
⚠️ Flat config resolves a rule's plugin from **the object the rule sits in** — an
unscoped `jsdoc/*` or `@typescript-eslint/*` override is a HARD config error once a
matching file is linted (v9 lints `.json` via `@eslint/json`). Scope by `files:`.

## 🔴🔥🔥 Playwright: `A.first().or(B.first())` is a UNION, not a choice

Broke `quality / E2E Tests` on the branch while green on `development`. The XP
Awards index rendered BOTH the create button AND "No items found" — which is
exactly how a correct empty index looks — so the union resolved to 2 nodes and
**strict mode threw**. 🔑 The assertion was only ever green while **exactly one**
of the two states was observable, i.e. a **race on render order**, and any change
to bundle content can flip it. Fix: `A.or(B).first()`.
🔑 It also *hid* a stronger check — the `expect(pageErrors).toEqual([])` line after
it never executed, so the branch had no verdict on JS pageerrors until it was fixed.

## Method notes

- **`development` was the discriminator, not intuition.** Both `Hydra Gates` and
  `Quality Report` are red on this PR *and* on `development`, with **byte-identical
  failing sets** (gate-19: 42 scenarios missing `@e2e`; gate-7: 1 IDOR method).
  Compare finding SETS, not statuses. E2E, by contrast, was green on `development`
  — so that one WAS mine to fix.
- ⏳ **`stylelint-fix` (hyphen) vs `stylelint:fix` (colon)** — the fleet-wide `css/`
  glob fix and gate-65 rule 8 looked for the colon spelling and **missed the hyphen
  one**, so `css/` stayed excluded from the fix script. Re-check across the fleet.
- `gh api .../jobs/<id>/logs` returns nothing while a run is `in_progress`; the
  per-job `steps[].conclusion` names the failing step immediately.

## 🔴🔥🔥 Post-merge verification: one baseline run is not a baseline

After merging all 18, `development` on every app shows **all frontend jobs green**
(Vue Quality eslint/stylelint, Frontend Build, Frontend Checks, Frontend Tests) with
`Hydra Gates` + `Quality Report` red exactly as before — the tracked pre-existing set.

Two apps showed a failure that was NOT in the single baseline run I had sampled
earlier, and both turned out to be pre-existing flakes — found only by sampling the
HISTORY:

- **openbuild** `E2E / version-rollback.spec.ts:314` — failed 08-12, failed 08-13
  09:26, succeeded 08-13 10:50 (the one run I had checked), failed again post-merge.
  Same test flaked on my PR and passed on its re-run.
- **zaakafhandelapp** `PHPUnit (PHP 8.3, NC stable34)` — the push run and the
  pull_request run **at the same timestamp, on identical code, disagree**: one cell
  fails, the other passes. It alternated all day before my merge.

🔑 **A flaky check answers whichever way you catch it.** Comparing one PR run against
one base run cannot distinguish "I broke it" from "it was already intermittent" —
list the last N runs of that specific job instead. I got this wrong in the safe
direction here (nothing was broken), but the same method would have hidden a real
regression behind a lucky green.
