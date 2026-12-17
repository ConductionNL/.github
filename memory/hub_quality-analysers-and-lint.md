---
name: hub_quality-analysers-and-lint
description: "Psalm, PHPStan and phpcs suppressions and caches, plus frontend lint and npm toolchain traps (eslint, stylelint, lockfiles, docs builds)"
metadata:
  type: reference
  node_type: hub
  hub: quality-tooling
  visibility: public
---
# Analysers And Lint

**Belongs here:** Psalm/PHPStan/phpcs scope, suppressions and result caches; running every analyser after a fix; eslint, stylelint, npm lockfile/override churn, and docs/JSDoc build breaks.

**Not here:** PHPMD → [[hub_quality-phpmd]]; coverage and tests → [[hub_quality-coverage-and-tests]]; hydra gates and CI verdict reading → [[hub_quality-gates-and-ci-verdicts]]

## 🔥🔥 NEVER attribute lockfile churn to your bump without a CONTROL run (2026-08-10)

`npm install` with **`package.json` completely unchanged** rewrites the lockfile —
and the churn differs **per repo**, so a fleet-wide rule of thumb is useless.
Three mechanisms measured on the same nc-vue bump, same day:

| repo | control diff (pin UNCHANGED) | mechanism |
|---|---|---|
| openregister | **53 packages flipped `dev` → production**, nothing deleted (~58 lines) | npm 11 rewriting an npm 10 lockfile (✅ openregister#2409) |
| docudesk | **0 ins / 710 del, 30 entries** | npm 11 **dedupes** the nested `@nextcloud/vue/node_modules/vite`, orphaning `rolldown`, `lightningcss`, `@oxc-project/types` + 27 platform binaries |
| decidesk | **0 lines** | its lockfile had already been npm-11-rewritten by earlier work |

🔑 **Regenerate the lockfile ONCE with the pin unchanged, record that diff, then
apply the bump.** Without it docudesk would have reported a **714-line diff and
blamed a UI bump for removing 30 packages it never touched**; the real bump was
**4 ins / 4 del, 1 package**.
⚠️ Repos declare `engines: npm ^10` and warn `EBADENGINE` on every install — the
trigger is running npm 11 against an npm-10-written lockfile.

## ❌🔥🔥🔥 RETRACTION — the "npm 11 lockfile churn differs per repo" finding was MY TOOLCHAIN (2026-08-10)

The section above recording three different churn shapes (openregister **53
packages flipped dev→production**, docudesk **0 ins / 710 del**, decidesk **0
lines**) is **WRONG**. Every one of those controls was run under the agents'
shell — **node 22 / npm 11.13.0** — while **every repo declares
`engines: node ^20, npm ^10` and CI runs node 20.20.2 / npm 10.8.2**.

**Re-run under npm 10.8.2, the control is 0 lines.** doriath +146/−1358,
launchpad +150/−1361, openbuild +115/−1351, portaliq 0/−27 all collapse to
**zero** (launchpad +1, npm normalising `license`), and the real bump diff is
**exactly +5/−5**.

🔑 **npm 11 prunes optional+peer entries that npm 10 still requires**, so a
lockfile written by npm 11 makes CI fail with:
`npm ci can only install packages when your package.json and package-lock.json
are in sync — Missing: pinia@4.0.2 from lock file`.

🔑🔥 **The tell was visible and missed: the four repos with non-zero "controls"
were exactly the four whose CI then failed.** A control that reports churn on an
unchanged file is not evidence about the repo — **it is evidence about the tool.**

✅ **Rule: match the toolchain CI declares before measuring anything.** Read
`engines` and the workflow's node version, then use it. And treat a non-zero
"nothing changed" control as a **red flag about your own environment**, not a
finding.

⚠️ Also corrected: **gate-55's registry is a HARDCODED `ICON_REGISTRY` set inside
`check_detail_page_discipline.py`** — the helper **never opens `node_modules`**,
and the `nextcloud-vue` mention in it is an explanatory comment. So **no nc-vue
version can move that verdict** (28 at vue3.6 and vue3.9, byte-identical). I had
told agents the registry "ships inside the package"; it does not.

⚠️ And **`#header-extra` does not exist in nc-vue at all** — positive-controlled
against the 3.9 dist: `row-actions` 45 files, `footer` 161, `cell-` 55,
`header-extra` **0**. The per-column slot is **`#column-<key>`** scoped
**`{ row, value }`**.

## 🔥🔥 An UNQUOTED glob in an npm script silently narrows the check

procest, 2026-08-11: `"stylelint": "stylelint src/**/*.vue …"` — **unquoted**, so
the SHELL expands it and `src/**/*.vue` becomes `src/*/*.vue`. **It has never
looked below one directory level.** Quoting it reports **203 pre-existing
violations CI has never seen.**

🔑 Same family as every other trap this session: the job runs, prints a verdict,
exits 0 — over a scope far smaller than its name implies. Check what a glob
actually matched, not that the command succeeded.

## 🔥🔥🔥 eslint died on a component's NAME — git and eslint-plugin-n disagree on `.gitignore` CASE

openregister, 2026-08-11. `.gitignore` carries scratch patterns like
`**/clearCache*` (with a comment warning they "must NOT match legitimate source
filenames"). **Git agrees they don't** — `git check-ignore` exits 1, because git
matches **case-sensitively**. So `ClearCacheDialog.vue` was committed normally and
was **lint-clean on its own**.

🔑🔥 **`eslint-plugin-n` reads the same `.gitignore` CASE-INSENSITIVELY**, so it
treated the file as ignored — and every **import** of it errored, while the file
itself passed. The failure appeared in the *importers*, nowhere near the cause.

🔑 **Proven by substitution, not by reading**: copy to `ZzProbeDialog.vue` →
error gone; rename back → error returns. Fixed with `!**/*.vue`, the negation
idiom the file already used.
⚠️ Related trap already recorded: `git check-ignore -q` **exits 0 when a NEGATION
matches** — see [[controls-that-pass-for-the-wrong-reason]]. Two tools
reading one file with different semantics is the theme.

## 2026-08-12 — WHAT EVERY GREEN SUPPRESSES, measured

🔑🔥 **"Tool X is green" is a claim about a CONFIGURED SCOPE, not about the code.** Measured
across three apps in one sweep:

| | openconnector | launchpad | hermiq |
|---|---|---|---|
| **phpcs green** over | **274 warnings** | **468 warnings** | 3 `@spec` warnings |
| PHPStan `[OK]` over | 84-entry baseline hiding **107** errors + 44 ignores | 31 ignore patterns | `reportUnmatchedIgnoredErrors: false` |
| Psalm `No errors` with | **48** types suppressed | **34** suppressed | **30** types hiding **161** findings |
| PHPMD clean over | **306** baselined | **106** baselined | — |
| seen by nothing but `php -l` | **342 files** | **177 files** | — |

🔴 **Psalm suppresses `UndefinedMagicMethod` in all of them — so Psalm's green is NOT
evidence about the `method_exists`/`__call` family.** hermiq's config also hid
`UndefinedInterfaceMethod` and `InvalidMethodCall`. ⚠️ Of hermiq's 30 suppressions, the
defect was the **18 that hid ZERO** — dead suppressions nobody could see through.
⚠️ **A suppression can cover a DIFFERENTLY-NAMED type**: `UnusedProperty` reports 0 of its
own while masking a `PossiblyUnusedProperty` that appears nowhere in the config. 🔑 **"type X
reports zero" is weaker than "removing X's suppression changes nothing"** — only a full run
of the config you intend to ship establishes the second.
⚠️ `phpcs.xml` sets `ignore_warnings_on_exit=1`, so `composer phpcs` exits **0** and the
workflow's `::warning::PHPCS found warnings` branch **never fires** — its only occurrence in
the log is **echoed script source**.
⚠️ **`Security (npm)` is green while reporting 5 low-severity advisories** — policy is
`--audit-level=critical --omit=dev`.
⚠️ **`Coverage Baseline Protection` is NOT a coverage check** — it asks only *"was the file
lowered in this diff?"* and passes in **4 s**. The real ratchet is two steps inside the
phpunit job, **in one matrix cell**.
⚠️ **`stylelint` lints a FRACTION of each repo** — unquoted globs, and POSIX `sh` has no
globstar, so `src/**/*.vue` expands to `src/*/*.vue`. **openconnector 8 of 74 files,
launchpad 31 of 82; `src/App.vue` unchecked in both.**

## Moved out of MEMORY.md (2026-08-29)

- 🔴🔥**nc-vue BUNDLES `dexie`/`dompurify`/`marked` WHILE DECLARING THEM PEERS** → [bundled-peer](reference_a-library-that-bundles-what-it-declares-as-a-peer.md). 🔑lockfile says ONE copy, runtime says two.
- 🔴🔥**DELETING AN npm `overrides` ENTRY DOES NOT UNDO IT — restore the LOCK** → [override-lock](reference_removing-an-npm-override-does-not-downgrade-the-lock.md).
- 🔴🔥**A PATCH THAT ONLY APPLIES WITH FUZZ IS ALREADY BROKEN** → [fuzzy-patch](reference_a-fuzzy-patch-hides-drift-until-the-patcher-gets-strict.md).
- 🔴🔥**A `.gitignore` SUBSTRING GLOB SWALLOWED A CLASS info.xml REGISTERS** → [gitignore-glob](reference_a-gitignore-substring-glob-swallows-real-source-files.md).

## 🔴 A STALE PHPSTAN RESULT CACHE AFTER A REBASE REPORTS HUNDREDS OF PHANTOM ERRORS (2026-09-11)

After rebasing a branch, `phpstan analyse` reported **778 errors** in openregister,
in files the branch never touched: `Class OCA\OpenRegister\Db\AgentMapper extends
unknown class OCP\AppFramework\Db\QBMapper` and friends, i.e. it had lost
Nextcloud's OCP symbols entirely. Both parent branches were 0 errors minutes
earlier.

`php vendor/bin/phpstan clear-result-cache` then a clean run: **0 errors**.

🔑 **ROOT CAUSE (found the same day by a subagent): phpstan's result cache lives
at `/tmp/phpstan`, SHARED BY EVERY CLONE ON THIS MACHINE.** Several agents run
phpstan in different openregister clones at once, so one clone reads a cache
written against another clone's tree. It reported 778 phantom errors to me and
810 to the agent, and two cold runs afterwards both said 0. `clear-result-cache`
works because it wipes the shared dir; it also wipes it under whoever else is
mid-run. Psalm showed the same shape (OCP classes present in `vendor/` reported
as undefined, exit 2 on a PRISTINE checkout too), so treat both as suspect when
other sessions are analysing in parallel. **Psalm's equivalent is `~/.cache/psalm`,
also shared:** a cached run reported 223 "OCP class does not exist" errors, and
the same tree with `--no-cache` reported ZERO. openregister's `composer psalm`
script already passes `--no-cache`, so CI never sees this; a bare
`./vendor/bin/psalm` does. Run psalm with `--no-cache` before quoting it.

🔑 The tell is the SHAPE: "unknown class" on a framework base class, in files
outside your diff. That is a resolution failure, not your change. Clear the cache
before believing a sudden mass of errors, and always clear it before quoting a
phpstan result in a PR body.

🔑 Same session: `composer psalm` exited 1 while printing no errors, under heavy
parallel load (composer's 300s process timeout kills the child). Re-run alone
before reporting a failure. Both are cases of [[read-the-exit-code-not-the-summary-line]]
in reverse: the exit code was real, the CAUSE was environmental.

## 🔴 `{placeholder}` IN A DOCS TABLE BREAKS THE DOCUSAURUS BUILD (2026-09-11)

nextcloud-vue's docs deploy failed on `/docs/components/cn-lock-indicator/` with
`ReferenceError: user is not defined`. The page had a table cell reading
`"Locked by {user}"` in plain prose. MDX parses `{user}` as a JSX expression, so
any unescaped `{identifier}` in a markdown docs page is code, not text. Backticks
fix it. It blocked the beta→main release PR, and the failing check was named
"Deploy Documentation", which sounds like an infrastructure step rather than a
content error.

🔑 Grep docs for `{identifier}` outside code spans when a Docusaurus build fails
for one path; the path it names IS the file.

- 🔴🔥**A FIX FOR ONE ANALYSER CAN CREATE A FINDING IN ANOTHER, SO RE-RUN ALL OF THEM** (2026-09-11, openregister#3615). Psalm could not narrow `$event` through a boolean held in a variable, so I rewrote the guard as one `instanceof` per branch. That left `$isCreate` assigned and never read. I re-ran PHPStan and Psalm, both clean, and pushed; **PHPMD caught it in CI** (`UnusedLocalVariable`), costing a CI round trip. 🔑the set is PHPCS + PHPMD (BOTH configs, `phpmd.xml` and hydra-gates' `phpmd-unusedparams.xml`) + Psalm + PHPStan + PHPUnit, and "I only touched one line for Psalm" is exactly when the other four go unrun.

- 🔴🔥**CLOSURE SYNTAX'S LEADING `?` IS NOT VALID TYPESCRIPT, AND IT KILLS `check:jsdoc` WITH EXIT 2** (2026-09-12, nextcloud-vue#1114, found by apps-extra-89 at the cost of a red CI cell). The ESLint 10 / `@nextcloud/eslint-config` 9 migration rewrites `@type {Function}` into real signatures. Written the Closure way, `{?(x) => y}` means "nullable function", but TypeScript has no leading `?`, so the **docgen template parser** dies and takes the whole `check:jsdoc` run with it. 🔑write `((x) => y)|null`. Relevant to every app that later takes a nextcloud-vue release carrying that migration, because the same rewrite happens app-side during `eslint --fix`.

- 🔴🔥**ASK EACH ANALYSER WHICH OF ITS OWN SUPPRESSIONS ARE DEAD BEFORE REFACTORING ANYTHING** (2026-09-19, dossiq#3035) → [dead-suppressions](reference_ask-the-analyser-which-of-its-own-suppressions-are-dead.md). A ratchet counts ANNOTATIONS, not findings, so a suppression that hides nothing is free to remove: **222 of dossiq's 802 did, revealing zero findings** (psalm 416→288, phpmd 386→292). 🔑`psalm --find-unused-psalm-suppress` answers directly; phpmd has no such report, so strip them all in a scratch copy, run **BOTH** rulesets (running only `phpmd.xml` called 217 dead when 94 were — `UnusedFormalParameter` lives in the other one), and prove it by re-running: the finding count must not move. **Remove each tag WITH the description that runs until the next tag or blank line** — orphaning that prose broke 128 phpcs sniffs and made `phpcbf` exit with a stack trace.
- 🔴 **RUN THE REPO'S OWN LINT SCRIPT, NOT THE LINTER ON THE FILES YOU PICKED.** nextcloud-vue #1236 went red on `@stylistic/max-statements-per-line` in a *test* file I had written, because I ran `eslint` on the changed `src/` file and the repo's `npm run lint` is `eslint src/ eslint/ testing/ tests/ e2e/`. The script is the contract; a hand-picked file list is a guess at it, and it silently omits exactly the directory you added files to. Same shape as [[porting-a-file-between-repos-inherits-the-target-repos-checks]] and [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]]. (2026-09-19)

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (18)

- [[a-colour-lint-test-reads-an-issue-number-in-a-css-comment-as-hex]]: nextcloud-vue's unit test that forbids hard-coded colours in the board-look CSS flags a comment like 'design-system#147' because '#147' parses as a hex colour; write 'pull request 147' in CSS comments
- [[a-fuzzy-patch-hides-drift-until-the-patcher-gets-strict]]: composer-patches 1.x applies fuzzily and hides patch drift; 2.x uses git apply (zero fuzz) and the drift surfaces as a total build failure — and a fuzzy re-apply can produce syntactically invalid code that a grep check calls success
- [[a-gitignore-substring-glob-swallows-real-source-files]]: A `**/*references*` ignore rule silently swallowed MigrateUserPreferences.php — git add skips ignored files without a word, so the class was missing while info.xml went on registering it
- [[a-library-that-bundles-what-it-declares-as-a-peer]]: nextcloud-vue both inlines and peer-declares dexie, dompurify and marked — the bundled copy wins, so consumers cannot patch it and any version bump breaks the app's boot.
- [[ask-the-analyser-which-of-its-own-suppressions-are-dead]]: Ask the analyser which of its own suppressions are dead
- [[ci-phpstan-has-no-openregister-classes-so-instanceof-does-not-narrow]]: CI's phpstan runs without OpenRegister on the path, so an instanceof check on an OR event class inside an if does not narrow and the method call fails as undefined while local phpstan with OR present is green
- [[eslint-suppressions-and-local-vs-ci-deps]]: eslint-suppressions.json --prune-suppressions run against the WRONG node_modules deletes entries CI still needs; and an autofix can rewrite translation KEYS
- [[nextcloud-vue-pr-needs-check-docs-jsdoc-docs-fresh-and-a-build-before-jest]]: A nextcloud-vue PR that adds a prop, slot or event is red on four docs-side checks that jest and eslint never run, and merge commits plus the packaging spec add two more surprises.
- [[nldesign-ocp-symlink-and-analyzer-theatre]]: nldesign vendor OCP symlink must be RELATIVE (../../../../../lib/public) to work in container AND host; composer '|| echo skipping' made phpstan/psalm/phpmd theatre (297 phantom errors, exit 0)
- [[npm-legacy-peer-deps-prunes-lockfile-peers]]: 3 ways a fleet bump silently corrupts the lockfile: --legacy-peer-deps prunes peers (444 pkgs), npm --save rewrites openregister's vue pin → EOVERRIDE, and local npm 11 re-prunes OPTIONAL entries that CI's npm 10 requires
- [[peer-linked-tool-families-must-be-bumped-together]]: A dependabot PR that bumps ONE member of a peer-linked tool family always fails, and never on the thing it changed — stylelint aborted with exit 78 before linting a file. Bump the family in one PR. Also: vue-router 5 peer-requires VITE, so it is unadoptable on webpack apps.
- [[porting-a-file-between-repos-inherits-the-target-repos-checks]]: A file that passes every check in the repo it was written in can still fail the next repo's, because the fleet's repos do not run the same checks.
- [[prettier-check-is-a-separate-ci-gate-from-eslint]]: launchpad CI runs prettier --check as its own job, so npm run lint and stylelint passing locally does not mean the format gate passes
- [[psalm-reports-no-callers-when-a-class-implements-an-undefined-interface]]: When a class implements an interface psalm cannot load (a sibling app absent in CI and no stub), psalm cannot analyse the class body and reports methods called inside it as unused; stub the interface instead of deleting the 'dead' code
- [[removing-an-npm-override-does-not-downgrade-the-lock]]: npm install never downgrades an already-locked version, so deleting a bad override leaves it pinned and the same failure repeats — and npm audit is happy with a tree whose build is broken
- [[spectral-display-only-failures-hides-adr-warnings]]: Spectral `-D` (display only failures) prints only errors by default, so an ADR lint reads clean while the checker's adrvalidator counts warnings and reports warn, not pass
- [[the-styleguide-executes-js-fences-in-a-component-md]]: vue-styleguidist COMPILES every ```js fence in a component's .md as a live example, so a bare method definition breaks the Deploy Dev Styleguide job with an unattributed SyntaxError
- [[vue3-eslint-preset-parser-and-prop-default-crash]]: The @nextcloud/eslint-config vue3 preset's bare-string parserOptions.parser causes hundreds of bogus valid-v-for errors; plus Vue 3 calls prop default() factories with no `this`

<!-- MEMBERS:END -->
