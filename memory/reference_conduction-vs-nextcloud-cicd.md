---
name: conduction-vs-nextcloud-cicd
description: "Where the Conduction fleet's CI/CD collides with Nextcloud's own app CI/CD — 4 spaces vs tabs, cs:check aliasing, ocp pinned below info.xml — and the measured config drift across all 18 core apps."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3acf43b2-20f1-48af-832e-12382d5b4840
  modified: 2026-08-12T07:54:56.567Z
  hub: evergreen-refs
  visibility: public
---

Measured 2026-08-12 from canonical `ConductionNL/<app>@development`. Report:
https://claude.ai/code/artifact/7c030ff5-913c-47f7-9b37-118a763bd1f2 · PR
ConductionNL/.github#375 (`quality-config/` + `docs/WayOfWork/ci-cd.md`).

## 🔴🔥🔥 We install BOTH PHP formatters and document the wrong one
`cs:check` / `cs:fix` are **`nextcloud/coding-standard`'s script names**, and in this
fleet they are **aliases for `phpcs` / `phpcbf`**. 17 of 18 apps also carry
`nextcloud/coding-standard:^1.4` in `require-dev` with **no `.php-cs-fixer.dist.php`
anywhere and no invocation in any workflow** — a dead dep that pulls
`php-cs-fixer/shim` into every `vendor/`, loaded and ready to reformat everything
to tabs. 🔑 **A contributor running the documented Nextcloud command gets our PEAR
4-space reformatting.**

Irreconcilable rules (a file cannot satisfy both): indentation **4 spaces vs tabs**
(`Config::setIndent("\t")`) · **next-line vs same-line** class/function brace ·
`(int) $x` vs `(int)$x` · `'a'.'b'` vs `'a' . 'b'`. Yoda: both disallow ✅.
⚠️ **No app ships an `.editorconfig`**; NC core's says `indent_style = tab`.

## 🔴🔥🔥 `nextcloud/ocp` is pinned a MAJOR BELOW the declared minimum
`info.xml` says NC **32–34** (16 apps); `nextcloud/ocp:^31.0` in **15**; PHPUnit runs
stable32/33; **nothing is tested on 34**. 🔑 the analyser cannot see anything
**removed** in 32/33/34 — which is exactly why the NC34 removal of `\OC::$server`
needed a hand-written PHPCS sniff. **No app's `psalm.xml` sets `phpVersion`**, so our
configs would fail NC's own `psalm.yml` outright. NC derives all of it from
`info.xml` via `icewind1991/nextcloud-version-matrix` — adopt that and the class of
bug disappears.
⚠️ Psalm is `errorLevel="4"` with ~34 suppressions incl. `InvalidArgument`,
`InvalidReturnType`, `InvalidMethodCall`, `UndefinedInterfaceMethod` and
`UndefinedClass` for all of `OCP\`. A green psalm leg ≈ "the file parses."

## 🔥🔥 Drift, measured (distinct contents, app-name + `<description>` normalised out)
`psalm.xml` · `phpstan.neon` · `playwright.config.ts` · `code-quality.yml` = **18 of 18
unique each**. `eslint.config.js` 17 · `phpmd.xml` 15 · `vitest.config.js` 14 ·
`phpcs.xml` 6 · `stylelint.config.js` 6 · `.prettierrc` **1** (and prettier is a
dependency in **none** — the only file we kept in sync is the one nothing reads).
- `phpcs.xml`'s 6 variants are mostly **one typo**: `openbuild` vs `openbuilt` in a
  comment separates the 8-app and 6-app groups. Real divergence: **`doriath` is
  missing 2 of 3 custom sniffs** (incl. NoLegacyServerAccessors) · `zaakafhandelapp`
  demotes 10 sniffs (debt #201) · `decidesk` has the SPDX `InvalidEndChar` downgrade.
- 🔴 **`NamedParametersSniff.php` — a custom RULE — has 6 versions.** `launchpad`'s is a
  525-line superset (knows `Entity` magic accessors); `opencatalogi`'s is a 231-line
  stub that calls `addWarning()` where the rest call `addError()`.

## 🔥 Frontend: we DO use NC's configs — the gap is version, not philosophy
17/18 extend `@nextcloud/eslint-config` (**^8.4.1** vs NC's ^9.0.1) and
`@nextcloud/stylelint-config` (**^2.4.0** vs ^3.2.2). eslint resolves to **8.57.1,
EOL**. ✅ flat config **does** load under 8.57.1 — verified from a live job log.
- 🔴 **13 apps run `stylelint src/**/*.vue …` UNQUOTED** → the *shell* expands it and
  without `globstar` `src/**/` is one level deep; nested components unlinted. Quoted
  in only procest/pipelinq/shillinq/doriath. See [[quality-tooling]].
- `npm run lint` = `eslint src`, **no `--max-warnings`** → warnings never fail.
- **No test script at all**: scholiq, portaliq, hermiq (records a skip = reads as pass).
- Tests: vitest ×11 / jest ×6 / none ×3. E2E: **Playwright (us) vs Cypress (NC)**.

## 🔥 Checks NC runs that we run NONE of
`lint-info-xml` (info.xml vs App Store XSD — our `quality.yml` never reads info.xml) ·
`occ app:check-code` (private-API use; we have one sniff for `\OC::$server` only) ·
**`occ integrity:sign-app`** → our packages ship **no `appinfo/signature.json`**, so an
installed app can't be integrity-verified · REUSE tool · PHPUnit on
mariadb/mysql/oci/sqlite (we do pgsql only).

## Architecture: ours is one reusable workflow, theirs is ~40 copied templates
All 18 call `ConductionNL/.github/.github/workflows/quality.yml@main` (18 job groups,
not the "four" the docs claimed). NC copies templates + a sync job. ⚠️ **NC pins every
action by commit SHA; we use floating tags — adopt the SHA pinning.**

## 🔧 Centralisation mechanism (MEASURED, phpcs 3.13.6 + 4.0.4)
`quality-config/` ships inside the existing `conduction/hydra-gates` composer package →
`composer install` is the pull, laptop == CI. App stub = 4 lines.
- ✅ rules AND custom sniffs **inherit through `<rule ref>`**, incl. sniff paths relative
  to the central ruleset. 🔑 my first fixture registered 1 sniff instead of 2 and looked
  like proof it can't work — **the fixture was wrong**: a sniff must be at
  `<Standard>/Sniffs/<Category>/<Name>Sniff.php` with a matching class.
- ⚠️ **`<file>` must stay in the app stub** — phpcs resolves it relative to the ruleset
  that DECLARES it and it propagates through `<rule ref>`, so a central `<file>lib</file>`
  becomes `quality-config/lib` in `vendor/` → exit 3 in every app.
- ⚠️ a `--` inside an XML comment makes a ruleset **unparseable** (exit 3 before any sniff
  registers). Caught only by running it.
- ❌ **Psalm has no config inheritance** — needs a generator or a drift gate.
  ❌ ESLint flat config resolves plugins relative to the config file, so a config in
  `vendor/` can't reach `node_modules` — needs an npm channel
  (`@conduction/nextcloud-vue`, already a dep of all 18, already exports `/eslint`).

## Docs that were WRONG (fixed in #375)
"PHPCS (PSR-12)" (it's PEAR-derived) · "four parallel quality gates" (18) ·
"Hydra … coming soon" (`enable-hydra-gates: true` in all 18) · "There are no
development builds" (`release-development.yml` in 14 apps; verified
**GitHub-prerelease-only**, never POSTs to apps.nextcloud.com).

Related: [[quality-tooling]] · [[always-fix-preexisting]] ·
[[every-coverage-number-is-a-floor]] · [[or-gotchas]]

## 🔴🔥🔥🔥 THE SAME PATH-RESOLUTION BUG, TWICE, IN ONE SITTING (08-12)
A centralised config file resolves its RELATIVE PATHS against **itself**, not the
consuming app — in *every* tool, with different syntax each time.
- **phpcs**: `<file>lib</file>` in the central ruleset → `vendor/.../quality-config/lib`,
  exit 3 in every app. Caught by a fixture; I wrote a load-bearing comment about it.
- **phpstan**: `paths: lib` in `phpstan-base.neon` → same defect, **shipped in v1.7.0**.
  Written minutes AFTER that comment. 🔑 **knowing the general rule did not transfer to
  the next tool.** Invisible because no app had adopted it yet — nothing was red.
  Fix = `%currentWorkingDirectory%/` prefixes (v1.7.1). ⚠️ psalm has NO inheritance at
  all; eslint/stylelint resolve `extends` against their own `node_modules` → npm only.

## 🔴🔥🔥 FOUR TIMES I REPORTED A RESULT THE INSTRUMENT COULDN'T GIVE (08-12)
1. **Packagist**: read `packagist.org/packages/<p>.json` (website, lags >30min) instead
   of `repo.packagist.org/p2/...` (what COMPOSER reads). Built a whole GitHub-App
   diagnosis around a failure that was not happening. 🔑 **query the endpoint the
   CONSUMER queries.**
2. **info.xml**: built a 13-app table from `xmllint`'s FIRST error. It short-circuits —
   6 apps had elements absent from the XSD *at any position*, invisible behind the
   first. 🔑 **a one-line-per-app summary of a short-circuiting validator is an
   inventory of first problems, not of problems.**
3. **`head`/`tail` in a pipeline swallow the exit code** — `cmd | head -1 && echo FAIL`
   fired on success 18×. Also `gh run view --job --log` returns 0 bytes, exits 0.
4. **`occ` refuses to run as root** when config.php is uid 1000 → sign step, integrity
   check AND the negative control all "failed" on environment. Proved nothing.

## ⚠️🔥🔥 SCOPE, NOT STATUS, DECIDES WHAT A GATE RUN MEANS
doriath pre-merge = **diff-scoped, 39 of 64 gates, SUCCESS**; post-merge = **`--full`,
57 of 65, FAILURE** on 149 pre-existing missing `@e2e`. Neither the green nor the red
was about the change. 🔑 **ADR-020: `--full` is NOT the gating mode.** Read the COVERAGE
line and the SCOPE before attributing anything.

## 🔧 Fleet migration mechanics that bit
- ⚠️ **changing `composer.json` without regenerating `composer.lock`** → `composer
  install` exit 4, EVERY php job dies before running a tool. Looks like the change
  broke the tools. Also: `--no-scripts` (post-update-cmd needs absent plugins),
  `git config --global url."https://github.com/".insteadOf "git@github.com:"` for
  ssh VCS repos, `safe.directory "*"` in docker.
- ⚠️ **regex over JSON** corrupted 3 `package.json` (glob already quoted → `[^"]*`
  stopped at the escaped quote). Parse it.
- ⚠️ **`git add -A -- ':!lib'` silently staged nothing** (git 2.25); and `$GA`
  containing "Ruben van der Linde" word-split every `-c user.name=` commit.
- ⚠️ a **stale index from a failed commit** swept the reformat into the config commit.
- ⚠️ **`npm install` on npm 11 drops 58 nested lock entries** npm 10 keeps → CI `npm ci`
  refuses → every npm job red incl. License/Security. Use `npx npm@10.8.2`.
- ⚠️ **disk hit 100% twice**; a truncated checkout reads exactly like a clean absence.

## 📊 The numbers that held up (positive control run first)
9,656 files reformatted / 0 remaining · 111,932 → **185** PHPCS findings once formatting
sniffs left · **619 files** hashed by `occ integrity:sign-app` (larpingapp) · launchpad
stylelint **31 → 82** `.vue` files, i.e. **51 never linted** · larpingapp PHPMD **43
rules before = 43 after**, dumped via `RuleSetFactory` not exit code.

## 🏁 State at end of 2026-08-12
`.github@main`: quality-config, **gate-65**, all 5 Nextcloud checks, release
bump-before-tag + `integrity:sign-app`. Packages: `conduction/coding-standard` v1.0.0,
`conduction/hydra-gates` **v1.7.1**, `@conduction/nextcloud-vue` **2.2.0-vue3.15** (has
`stylelint/`). Merged: **4 of 18** core, **6 of 7** non-core NC34.
⚠️ **gate-65 only enforces `phpcs.xml`** — phpmd/phpstan/frontend can drift straight
back. ⚠️ 6 apps have DIVERGENT phpmd rulesets (shillinq 11 relaxations); 4 apps
(launchpad, procest, decidesk, hermiq) **never import `conductionVue3Fixes`** so zero
`vue/no-deprecated-*` rules are active.

**2026-11-18:** "we do pgsql only" is no longer fleet-wide. Ruben asked to switch the database matrix on for openregister, launchpad and keepiq: PHPUnit now runs on PostgreSQL, MySQL 8.4 and SQLite (openregister#10672 to main, launchpad#1309 and keepiq#1903 to development). The matrix is an opt-in input of the shared quality workflow; no other app uses it. Whether the tests pass on MySQL/SQLite was unknown at merge (hosted CI down until about 1 Dec 2026); expect the first hosted run to surface real database bugs.
