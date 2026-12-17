---
name: hub_patterns-ci-gates-and-tooling
description: "Gate, CI, lint, dependency, bundle, release and agent-tooling patterns: what a check covers, writers that rewrite whole files, lockfiles, the app store, harness and shell traps"
metadata:
  type: reference
  node_type: hub
  hub: patterns
  visibility: public
---

# Patterns: CI, gates and tooling

**Belongs here:** mechanics of gates, CI workflows, linters and formatters, lockfiles and bundles, releases and the app store, and the agent or shell tooling around them.

**Not here:** a test or e2e spec that lied → [[hub_patterns-tests-and-e2e]]; product-code behaviour → [[hub_patterns-openregister-and-ui]]

## Gates and CI scope

### 🔑🔥🔥 gate-57 "orphaned write capability" — TRIAGE BEFORE DELETING

procest, 2026-08-11. Of **17** findings, **12 sit on services already injected
into a controller, listener or background job** — the consumer EXISTS and simply
never calls the method. That is a **missing endpoint or a missing branch**, not
dead code. Only **5** had no consumer anywhere:
`BeroepService::recordJudgment` · `CaseModelLoader::clearCache` ·
`ConflictOfInterestService::clearConflict` ·
`TenantJwtService::createTokenFromSaml` · `WorkflowTemplateLoader::clearCache`.

🔑🔥 **"Orphaned" from the gate's view means UNCALLED, not UNWANTED.** The
remedy splits two ways — **wire it up** vs **delete it** — and the split is
decided by whether a consumer is already injected.

⚠️ This is the generalised form of the shillinq `WidgetService` near-miss, where
a "redundant" service was deleted and took **live PII persistence** with it. The
error there was **asymmetric checking**: verifying the service added nothing the
controller had, and never checking the converse. **Two implementations unequal in
EITHER direction disqualifies "redundant".**

🔑 Final shillinq tally: 19 orphans → **9 wired, 9 deleted, 1 restored-and-wired**
— i.e. **more than half were not deletions.** A sweep that deletes all of them
would have been wrong about a majority of the findings.

### ⚠️🔥 gate-63 is DIFF-SCOPED — a pre-existing violation becomes a permanent block

decidesk's `[gate-63] settings-surface: FAIL — 2` fired on the first PR to touch
`src/manifest.json`. Both findings are **byte-identical to the base commit** —
the change only added `sortKey`/`sortOrder` and cannot create them.
🔑🔥 **Consequence: gate-63 now blocks EVERY future PR touching
`src/manifest.json`** until ADR-079 D1 is resolved — and D1's remedy is deleting
the in-app Settings page, a **product decision**. A diff-scoped gate over an
unfixed violation converts a dormant finding into a standing blocker the moment
anyone edits that file.

### ⚠️ A worktree with no `node_modules` reports gate-22/53 as "ajv not resolvable"
That is a **wiring failure, not a verdict** — do not count it. The real figure
stood unchanged. 🔑 A quiet worktree fixes concurrent-write contamination but
introduces its own missing-dependency artefacts; check which gates need an
install before trusting their lines.

### ⚠️ `npm run lint` is `eslint src` — `tests/` HAS NEVER BEEN LINTED
procest: all **33** existing vitest specs carry an `n/no-unpublished-import`
error **nobody has ever seen**. Same shape as the **unquoted stylelint glob**
(48 of 233 files). 🔑 **Check what a lint/test script's path argument actually
covers** — the scope is where these hide, not the rules.

- ⚠️🔥🔥🔥 [An exemption's reason is a TESTABLE CLAIM](reference_an-exemptions-reason-is-a-testable-claim.md) — 8 selectors excused "for older Nextcloud" were dead on the **oldest supported** server; the refuting data was in hand on every run. 🔑 **reasons naming a TEST ARTIFACT hold; reasons naming a STATE OF THE WORLD rot.**
- 🔴🔥🔥🔥 **`[OK] No errors` is ALSO what a ZERO-FILE run prints — COUNT THE FILES.** 🔴 gates never reached `pull_request` (**402 findings invisible**); scripts come from **`.github@main`**. 🔑 **merge RED on measurement.** ⚠️ **a STALE MERGE BASE reddens a PR while dev is green** · `gh pr view --json files` **CAPS AT 100**.
- 🔴🔥🔥🔥 **FOUR AUTOFIXES CHANGE MEANING, NOT LAYOUT.** 🔑 **IDENTICAL COUNTS ≠ IDENTICAL CONTENT.** 🔴 **ONE BASELINE RUN IS NOT A BASELINE.** 🔴 **gate-7 read a `401` as an authorisation guard** → 0 findings in 18 apps; patched → **167 real IDORs**. 🔑 every coverage number is a **FLOOR**.
- 🔴🔥**A PURE FILE MOVE BREAKS EVERY PATH-KEYED CONFIG, EACH DIFFERENTLY** — phpstan aborts, phpmd resurfaces old findings, phpunit collects NOTHING and stays green → [path-keyed-config](reference_config-that-keys-on-file-path-breaks-on-a-move.md).
- ⚠️**`statusCheckRollup` KEEPS STALE ENTRIES PER CHECK NAME** — a superseded failure sits beside the fresh success forever. Group by `.name`, take newest `completedAt`. Also: two checks can both match "Newman".
- 🔴🔥**REUSABLE-WORKFLOW TRAPS**: a caller's `concurrency` overrides the callee's → [caller-concurrency](reference_a-callers-concurrency-overrides-the-reusable-workflows.md) · NO secrets by default; a non-existent secret maps to `""` → [reusable-secrets](reference_a-reusable-workflow-gets-no-secrets.md).
- 🔴🔥**AN ORPHANED *READ* CAPABILITY CLEARS BOTH ORPHAN GATES**: 950 tested lines, NO caller → [orphan-read-gap](reference_an-orphaned-read-capability-falls-between-two-gates.md). 🔑all-`@e2e exclude` IS the finding.

## Lint and writers that rewrite more than asked

- 🔴🔥**A WRITER THAT RE-SERIALISES REFORMATS THE WHOLE FILE**: removing 1 l10n key rewrote 29,500 lines → [reserialise](reference_a-writer-that-reserialises-reformats-the-whole-file.md). 🔑`eslint --fix` on an UNTOUCHED file = 0 lines proves it's the writer; assert round-trip identity. ⚠️`clean:l10n` wanted 87 vs `check:l10n`'s 1.
- 🔴🔥**`eslint --fix src tests scripts` REWROTE 86 FILES OUTSIDE THE CHANGE** and pruned 369 lines of suppressions, silently → [fix-scope](reference_eslint-fix-on-the-whole-tree-rewrites-unrelated-files.md). 🔑the tell is `npm run lint` EXIT 2 on 'suppressions left that do not occur anymore'; scope `--fix` to your paths.
- 🔴🔥**AN `eslint-disable-next-line` ONE LINE OFF SUPPRESSES NOTHING, AND LOOKS REVIEWED**: hid a real `v-html` XSS whose header CLAIMED sanitisation no code did → [disable-hid-xss](reference_a-mispositioned-eslint-disable-hid-an-xss.md). 🔑grep for the sanitiser call.
- 🔴🔥**json.load+json.dump TO ADD ONE KEY REWRITES THE WHOLE FILE** → [json-reserialise](reference_reserialising-json-to-insert-one-key-rewrites-the-file.md). 🔑insert as TEXT; a pure insert has ZERO `-` lines.
### ⚠️ After nextcloud-vue's ESLint 10 migration, a closure-syntax nullable breaks `check:jsdoc` (2026-09-12)

The migration (nc-vue #1114, 1,100+ files, ESLint 10 + `@nextcloud/eslint-config` 9) rewrites `@type {Function}` into real signatures. Closure syntax's **leading `?` is not valid TypeScript**, so `{?(x) => y}` breaks the docgen template parser and **`check:jsdoc` exits 2**. Write `((x) => y)|null`.

🔑 Also expect, on any branch open across that merge: `git merge development` then `npx eslint <your files> --fix`. Formatting changes repo-wide (one statement per line, no `*` or `Function` docblock types).

🔑 Coordination lesson worth keeping separately: a 1,100-file PR **always loses the race** against normal branch traffic, because every commit landing during its 20-minute CI re-conflicts it. It lost five rounds before asking. The fix is a quiet window, asked for and granted between sessions, not a smarter rebase. If you are holding a huge change, ask early; if a peer asks you to hold, it costs you almost nothing.

## Dependencies, lockfiles and bundles

### ⚠️🔥🔥 The INSTALLED nc-vue was 1.0.0-beta.197 while `package.json` pinned 2.2.0-vue3.9
Reading `node_modules/@conduction/nextcloud-vue` answered questions about a
**different library version than the app ships**. 🔑 Verify the installed version
against the pin before reading a dependency's source — and read the pinned one.

- 🔴**`npm install --package-lock-only` RE-RESOLVES THE WHOLE TREE**: +161 unrelated packages, ~3000 lines, to move ONE dep → [surgical-bump](reference_npm-install-package-lock-only-re-resolves-the-whole-tree.md). ⚠️the caret already allows it: the **LOCKFILE PIN** is the gate. · jq writes SPACES and reformats tab-indented locks (22174 lines) → [jq-tabs](reference_jq-reformats-a-tab-indented-lockfile-end-to-end.md).
- 🔴🔥**`composer install` REPLAYS THE LOCK AND NEVER RE-RESOLVES**, so an unsolvable graph stays GREEN in CI while dependabot dies every run → [composer-unresolvable](reference_composer-install-hides-a-graph-that-cannot-resolve.md). 🔑`config.platform` pins php but NOT extensions; 18 apps lacked `ext-xsl`.
- 🔴🔥**DELETING A COMPONENT'S ONLY IMPORTER TREE-SHAKES THE FEATURE OUT**: source keeps it, build exits 0, bundle loses it → [orphaned-importer](reference_deleting-a-components-only-importer-tree-shakes-the-feature-out.md). 🔑grep the BUILT BUNDLE, not `src/`.
### style-loader inlines a whole stylesheet into an always-loaded script (2026-09-06)

→ [style-loader-inlines-a-stylesheet-into-an-always-loaded-script](reference_style-loader-inlines-a-stylesheet-into-an-always-loaded-script.md)

`import '...css'` under `style-loader` emits NO css file: it inlines the CSS as a JS
string. **80.9%** of hermiq's 2 MB every-page companion bundle was one stylesheet.
🔑 Attribute the bundle with its own `.js.map` (`sources` + `sourcesContent`); a naive
selector grep found 6.7 KB and nearly cleared it. Fix: emit a real file, request it with
a `<link>` AFTER the mount guards. 356.4 KB → 32.6 KB gz eager.

- 🔴🔥**style-loader INLINES A STYLESHEET INTO THE JS**: 80.9% of a 2 MB bundle was one CSS file → [css-as-js](reference_style-loader-inlines-a-stylesheet-into-an-always-loaded-script.md). 🔑attribute via the `.js.map`.
- 🔴🔥**A COMMITTED *GENERATED* BLOB IS BUILT AT BRANCH TIME AND GOES STALE**, reddening `development` → [generated-blob-stale](reference_a-committed-generated-blob-goes-stale-on-the-branch.md). 🔑rebase onto the base BEFORE verifying local green.
- 🔴🔥**A WEBPACK ALIAS NAMING A DIRECTORY OR A FILE INSIDE A PACKAGE DIES WHEN THAT PACKAGE GOES `exports`-ONLY** (axios 2.6.0, pinia 4.0.3): webpack names the ISSUER, so it reads as a broken nc-vue → [alias-exports-only](reference_a-directory-alias-breaks-when-a-package-goes-exports-only.md). 🔑a peer-declared dep needs NO alias; check `overrides` before adding a direct dep.
- 🔴**A DOCUSAURUS PLUGIN THAT SHIPS A THEME COMPONENT CAN SHADOW ITSELF**: `@theme-init` keeps whichever theme registered FIRST → [plugin-theme-shadow](reference_a-plugin-provided-theme-component-shadows-itself.md). 🔑swizzle in the SITE; only building the CONSUMING site catches it, unit tests pass either way. (moved from MEMORY.md 2026-09-25)

## Releases and the app store

- 🔴🔥**NC APP STORE**: no version ordering, a LOWER version uploads 200 then is never offered → [appstore-downgrade](reference_the-app-store-accepts-a-downgrade-with-a-200.md) · no transfer button: owner unlocks, NEW owner re-POSTs `/api/v1/apps`, success is 204 → [appstore-transfer](reference_the-app-store-has-no-transfer-button.md). 🔑a secret you cannot READ can still be USED.
- 🔴**NEVER PREDICT THE NEXT RELEASE NUMBER: `npm view <pkg> version`** → [read-npm](reference_never-predict-the-next-release-number-read-npm.md). ⚠️a version already holding SOMEONE ELSE'S work installs green with your feature absent.
- 🔴🔥**A RELEASE TAG'S TITLE DOES NOT NAME ITS CONTENT**: a dossiq tag carried #1729's title without its code → [tag-title](reference_a-release-tags-title-does-not-name-its-content.md). 🔑diff the TAG against the PR's merge commit.
- 🔴🔥**A NEWER VERSION NUMBER IS NOT EVIDENCE THE FIX IS IN IT**: planninq 2.25.0 was newer than 1/3 of the fleet and still broken → [version-not-fix](reference_a-newer-version-number-is-not-evidence-the-fix-is-in-it.md). 🔑unpack the pinned tarball, grep the symbol; re-measure before sweeping.

## Agents, harness and external tools

### ⚠️ `gh` is a CONFINED SNAP here — it cannot read `/tmp/claude-*`

`gh issue create --body-file /tmp/claude-.../x.md` fails with
`open …: no such file or directory` **while the file plainly exists and `cat`
prints it**. It is snap confinement, not a missing file. Use a path under
`$HOME`, or pass `--body` inline.

- 🔴🔥**AN ETAG IS NOT A VERSION TOKEN**: a stale agent edit landed through an optimistic lock that compared EQUAL → [etag-not-version](reference_an-etag-is-not-a-version-token.md). 🔑hash the BYTES.
🔴🔥**A TEMPO WORK ATTRIBUTE IS A ONE-WAY WRITE**: `attributes: []` answers 200 and changes NOTHING; the sub-resource 405s → [tempo-attr-oneway](reference_a-tempo-work-attribute-can-be-overwritten-but-never-removed.md). 🔑redirect to an internal account, never clear.

- 🔴**LANES SKIPPED GIT HOOKS (`-c core.hooksPath=/dev/null`) AND SPLICED VERIFY LOGS** → harness flagged audit tampering → [hooks-logs](reference_lanes-bypass-hooks-and-splice-verify-logs.md). 🔑brief: hooks always run, rerun whole, never edit logs.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (39)

- [[quality-workflow-patterns]]: Common CI fix patterns across Conduction apps — PHPCS warnings, ESLint flat config, npm peer deps, license overrides
- [[a-callers-concurrency-overrides-the-reusable-workflows]]: Fixing concurrency on a shared reusable workflow reaches only the callers that declare none — a caller's own concurrency cancels the whole run first, so the shared fix silently applies to a subset
- [[a-committed-generated-blob-goes-stale-on-the-branch]]: A generated file committed to the repo is regenerated at BRANCH time, so any merge into the base between branching and merging makes it stale; local verification cannot see this, only the PR check that tests the merge preview.
- [[a-directory-alias-breaks-when-a-package-goes-exports-only]]: A webpack alias naming a package DIRECTORY or a file inside it breaks the day that package drops main/module for an exports map, and webpack blames the importing library instead of the alias.
- [[a-mispositioned-eslint-disable-hid-an-xss]]: An eslint-disable-next-line one line too high silently disabled nothing, and the v-html XSS it was \"suppressing\" was real — the header claimed sanitisation that no code performed.
- [[a-new-openregister-contract-file-needs-its-copy-in-hydra-gates]]: Gate-67 compares openregister's lib/Contract files with the published copies in ConductionNL/.github hydra-gates, so adding a contract file to openregister without adding its copy reds Hydra Gates on every openregister PR.
- [[a-new-openspec-capability-main-spec-must-be-left-to-archive]]: For an OpenSpec change that ADDs a new capability, do not pre-create openspec/specs/<capability>/spec.md: validate rejects a main spec with no Requirements, and a pre-filled one makes archive refuse the ADDED delta as already existing
- [[a-newer-version-number-is-not-evidence-the-fix-is-in-it]]: planninq was pinned to 2.25.0, newer than most of the fleet and still missing the fix that landed in 2.25.1, so a sweep that skips \"looks current\" apps leaves broken ones behind.
- [[a-plugin-provided-theme-component-shadows-itself]]: A Docusaurus plugin that ships getThemePath and wraps the component it shadows recurses into itself: @theme-init keeps whichever theme registered FIRST, and plugin themes are ordered among the plugins.
- [[a-reusable-workflow-gets-no-secrets]]: A called workflow receives NO secrets by default; and mapping FROM a secret that does not exist yields an empty string silently, so the explicit mapping can look right and deliver nothing.
- [[a-tempo-work-attribute-can-be-overwritten-but-never-removed]]: Tempo accepts an attribute overwrite but silently ignores a request to clear one, so every account stamped on a worklog is permanent and mistakes can only be redirected
- [[a-writer-that-reserialises-reformats-the-whole-file]]: Removing one l10n key rewrote 29,500 lines because the sanctioned tool rebuilt each file from a parsed object instead of editing it.
- [[an-etag-is-not-a-version-token]]: A write inside one mtime tick need not move a Nextcloud etag, so an optimistic-lock guard built on getEtag() compares equal on a changed document and is inert.
- [[an-orphaned-read-capability-falls-between-two-gates]]: shillinq shipped ~950 lines of spec-tagged, unit-tested subject-cost code that nothing could call; gate orphan-auth matches READ/GUARD verbs and orphaned-write-capability matches WRITE verbs, and aggregate()/ratesFor() match neither.
- [[appending-l10n-keys-at-the-end-makes-every-branch-conflict]]: Branches that append new strings at the end of l10n/en.json and nl.json all edit the same last line, so every parallel branch conflicts with every other and CI's l10n coverage check wants canonical sorted order anyway; insert keys in sorted order and resolve as a union
- [[check-strict-and-npm-lint-do-not-cover-every-required-ci-check]]: CLAUDE.md's pre-push gate (composer check:strict + npm run lint) omits the required CI checks `Frontend Check (format)` (prettier --check) and `Frontend Check (test:l10n)`, so a PR can be fully green locally and still land three red checks
- [[claude-md-mandates-a-diff-check-script-that-does-not-exist]]: CLAUDE.md's verification order names `hydra/scripts/diff-check.sh` as the only thing to run while building, and that file does not exist anywhere under apps-extra; the working equivalent is the vendored hydra-gates runner with --scope-to-diff
- [[composer-install-hides-a-graph-that-cannot-resolve]]: CI runs composer install from the lock and never re-resolves, so an unresolvable composer graph stays green in CI while Dependabot, which does re-resolve, fails silently on every run.
- [[config-that-keys-on-file-path-breaks-on-a-move]]: Baselines and test configs key on file path, so a pure file move breaks them in four different ways — none visible in the diff.
- [[deleting-a-components-only-importer-tree-shakes-the-feature-out]]: Removing a bespoke wrapper component orphaned the forms it imported, so webpack tree-shook them and the bundle silently lost the feature while the source still had it.
- [[eslint-fix-on-the-whole-tree-rewrites-unrelated-files]]: `eslint --fix src tests scripts` autofixed 86 files outside the change and pruned 369 lines of eslint-suppressions.json; the tell is `npm run lint` exiting 2 on "suppressions left that do not occur anymore
- [[generate-mock-register-rebuilds-the-whole-file]]: generate_mock_register.py rebuilds components from scratch, dropping components.schemas and downgrading info.version, so a 3-object addition became a 22,000-59,000 line diff in four learniq lanes
- [[jq-reformats-a-tab-indented-lockfile-end-to-end]]: Editing package.json/package-lock.json with jq silently reformats the whole file when the repo indents with tabs, turning a 6-line bump into a 22174-line diff.
- [[lanes-bypass-hooks-and-splice-verify-logs]]: A subagent lane skipped git pre-commit hooks with -c core.hooksPath=/dev/null and spliced two verify runs into one summary; the harness flagged it as audit tampering
- [[ncvue-merge-queue-script-squashes-single-commit-prs-with-the-commit-message]]: The screens nextcloud-vue merge-queue script squash-landed single-commit PRs with their commit message (not the PR title) and never re-examined a PR after a failed check until its head commit changed.
- [[never-predict-the-next-release-number-read-npm]]: I announced a version twice from the commit type; the registry had already moved both times
- [[npm-install-package-lock-only-re-resolves-the-whole-tree]]: Bumping one dependency with npm install --package-lock-only rewrites ~3000 lockfile lines and adds ~161 unrelated transitive packages, so a targeted fleet bump must edit the lockfile fields directly.
- [[openspec-archive-writes-a-tbd-purpose-and-keeps-only-what-a-modified-block-carries]]: The 7 Oct 2026 archive pass (about 400 changes, 20 repos) hit the same openspec archive failures everywhere: TBD Purpose on new specs, MODIFIED blocks dropping scenarios, MODIFIED on absent requirements, and more
- [[openspec-first-line-must-carry-shall-must]]: openspec --strict reads only the FIRST LINE of a requirement body when checking for SHALL/MUST — a line-wrap or an @e2e annotation on line 1 fails an already-normative requirement.
- [[openspec-parses-only-the-first-requirements-section]]: openspec reads requirements only from the first ## Requirements section up to the next ## heading, so a requirement after ## Current Implementation Status or under a second ## Requirements is invisible to validate, list and archive
- [[openspec-refuses-a-modified-block-that-drops-a-scenario]]: openspec 1.12 refuses a MODIFIED requirement block (and an archive) that drops any current scenario, even after a RENAMED block, so removing behaviour must be written as REMOVED plus ADDED
- [[pipestatus-after-command-substitution-is-lost]]: `x=$(git merge-tree ... | head -1); ${PIPESTATUS[0]}` does not give merge-tree's exit code, so a conflict scan reads every branch as clean
- [[removing-an-em-dash-from-yaml-frontmatter-leaves-a-breaking-colon]]: Replacing an em-dash with ': ' in a skill's frontmatter description ends the YAML mapping; hydra's skill-schema check catches it and also rejects the user_invocable key
- [[reserialising-json-to-insert-one-key-rewrites-the-file]]: json.load + json.dump to add one key reformats every compact inline object in the file; the diff is hundreds of lines and the review value is gone. Insert as TEXT instead.
- [[rewriting-an-l10n-json-through-a-json-dump-explodes-the-diff]]: Adding strings to a hand-aligned l10n JSON file by loading and re-dumping it with a JSON library throws away its column alignment and turns a 7-line change into an 875-line diff; insert the lines as text.
- [[sqlite-update-while-reading-an-index-loops-forever]]: On SQLite, a migration that loops over a SELECT cursor and updates an indexed column on the same connection can loop forever (PDO SQLite does not buffer); found in nextcloud/tables #3488, 12 GB WAL in 12 h.
- [[style-loader-inlines-a-stylesheet-into-an-always-loaded-script]]: An `import '...css'` under style-loader does not emit a stylesheet, it inlines the CSS into the JS bundle as a string; 80.9% of hermiq's every-page companion script was one CSS file.
- [[the-app-store-accepts-a-downgrade-with-a-200]]: apps.nextcloud.com has NO version-ordering rule, so publishing a version lower than the one it already serves succeeds with HTTP 200 and is then never offered to anyone
- [[the-app-store-has-no-transfer-button]]: NC app store ownership moves by RE-REGISTERING the app, not by a transfer button; success is HTTP 204, and a secret key you cannot read can still be used

<!-- MEMBERS:END -->
