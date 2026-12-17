---
name: hub_tests-runs-that-never-ran
description: "Tests, files, suites and CI jobs that were never collected, never loaded or never ran, and the local-green vs CI-red divergences that hide them"
metadata:
  type: reference
  node_type: hub
  hub: hub_tests-that-cannot-fail
  visibility: public
---
# Tests and runs that never ran

**Belongs here:** a green or "no failures" verdict that measured nothing: uncollected directories, files reporting 0 tests, default suites, cancelled or truncated runs, linters with no config, tools that never started, and environments where a rule cannot fire locally.

**Not here:** tests that ran and could not fail → [[hub_tests-assertions-and-mutation-checks]]; stubs that differ locally and in CI → [[hub_tests-doubles-and-fixtures]]; CI checks and rollups that lie in general → [[hub_ci-lies]]

## Tests never collected

- 🔴🔥**A TEST DIRECTORY DIFFERING ONLY BY CASE IS NEVER COLLECTED**: `phpunit.xml` names `./tests/unit` while `./tests/Unit` sits beside it, so 7 larpinq and 12 filinq tests had NEVER run — no error, no skip, just a smaller count → [case-dir-uncollected](reference_a-test-directory-that-differs-only-by-case-is-never-collected.md). 🔑`phpunit --list-tests | grep -c ' - '` before/after. ⚠️RUN them before moving: 6 of filinq's errored on a STUB SHORTER THAN THE INTERFACE (`getAppPath` missing from the stub `IAppManager`), which reads as a broken test, not a stub gap.

- 🔴🔥**TWO TEST COLLECTORS WITH OPPOSITE EXCLUSIONS** — out of `tests/e2e/` means into JEST's → [two-collectors](reference_two-test-collectors-with-opposite-exclusions.md). 🔑verify with `--listTests`.

- 🔴🔥**A PLAYWRIGHT CALLBACK'S DESTRUCTURING IS A FIXTURE REQUEST**: `page`→`_page` made portaliq collect **0 tests** → [lint-src-only](reference_eslint-src-never-linted-tests-and-scripts.md). 🔑`{ page: _page }`. ⚠️eslint stayed GREEN: only `playwright test --list` sees it.

- 🔴🔥**`phpunit tests/Unit/Repair/` IS NOT `phpunit tests/Unit/`**: 118 green merged a PR reddening 13 tests elsewhere; phpcs/phpstan/psalm/76 gates green too → [subdir-not-suite](reference_running-a-subdirectory-is-not-running-the-suite.md). 🔑pre-check `grep -rn "'<oldSlug>'" tests/`.

- 🔴🔥**COLLECTING A SPEC IS NOT RUNNING IT**: `--list` passed on 17 specs; the first real run failed 8 of 11 → [collect-not-run](reference_collecting-a-spec-is-not-running-it.md). 🔑the setup-wizard modal eats CLICKS only, so URL-nav tests pass.

### A `vi.mock` factory that omits an import makes the whole FILE report `0 test` (2026-09-12)

dossiq#2561 added `NcEmptyContent` to `CaseTypeList.vue`. `caseTypeListRowClick.spec.js` mocks `@nextcloud/vue` with a **factory**, which REPLACES the module, and the factory did not list `NcEmptyContent`. The missing import threw during import, so the file reported **`0 test`**.

🔑 **Its three tests did not fail. They never started.** The suite tally went from 1315 to **1312** and read green apart from the exit code. A file that reports `0 test` is indistinguishable from a file that passed, unless you are watching the total.

⚠️ **Watch the test COUNT, not just the verdict.** The same shape as a skipped spec, a filtered matrix leg and a cancelled run: nothing failed, so nothing looks wrong. Any `vi.mock` with a factory silently breaks every time the component under test adds an import from that module.

### A FILE-LEVEL `@e2e exclude` swallows every scenario beneath it — 1,253 of dossiq's 3,511 (2026-09-20)

A lane closing the digital-post rows found gate-19 PASSing on a spec whose scenarios had
no e2e tests. The cause: a **file-level `@e2e exclude` in the spec's Purpose section**,
inherited from `development` — *"Pure backend REST API integration; no Playwright UI
surface."* It swallowed **all 29 scenarios in that file**, including the two that DO
have e2e tests. Its predecessor had reworded that line rather than removing it, so it
survived a review. Removing it exposed 12 genuinely uncovered scenarios.

I then swept dossiq's 202 spec files and the scale is the finding:

```
total scenarios            3511
files w/ file-level exclude  63
scenarios swallowed        1253   (35% of all)
worst: zgw-api-mapping 90, task-management 75, dossiq-case-management 60,
       roles-decisions 57, openregister-integration 55, dossiq-app-scaffold 52
```

🔑 **So gate-19's "1301 inherited findings" is an UNDERCOUNT**, and not by a little: a
further ~1,253 scenarios are not counted as uncovered because they are not counted at
all. A per-scenario exclude is visible debt; a file-level one is invisible debt that
reads as a deliberate decision made once, long ago, by someone who may only have meant
it about the file as it stood that day.

🔑 **The honest form** is what that lane did: delete the file-level line, let the gate
name every scenario, then give each one its own reason-bearing exclude naming the unit
test that covers it — or say plainly that none does. Same finding count, but now each
claim is attributable and a new scenario is not silently pre-excluded at birth.

Related: [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]] —
identical shape, larger blast radius, and here the "comment" is machine-read.

- 🔴🔥**A MOUNTED CHECKOUT INHERITS THE HOST REPO'S TSCONFIG**: no tsconfig of its own → vite/oxc walked up into `workspace/server/tsconfig.json` (extends an unresolvable `@vue/tsconfig`), so every `.ts` spec died BEFORE collection → [mounted-tsconfig](reference_a-mounted-checkout-inherits-the-host-repos-tsconfig.md). 🔑"1 failed | 175 passed" with **0 tests collected** still printed "1680 passed"; read the test COUNT (1680→1690). Green in a clone and on CI, because neither has a parent tsconfig. Guard must be `.js`, or it goes dark with what it guards. (buildiq#903, 2026-09-22)

- 🔴🔥**A COMMENT CLAIMING COVERAGE ELSEWHERE STOPS ANYONE LOOKING**: "runs in opsx-verify" hid 7 untested requirements for ~8 months; "asserted in its own suite" hid a dark feature → [coverage-elsewhere](reference_a-comment-claiming-coverage-elsewhere-stops-anyone-looking.md). 🔑NAME the file and test, or it can never be checked.

## Suites and CI jobs that did not run

- 🔴🔥**A SKIP CANNOT TELL "NEVER SEEDED" FROM "THE SEEDER FAILED"** → [skip-absent-vs-broken](reference_a-skip-cannot-tell-absent-from-broken.md). Prefer an explicit opt-in env var over auto-detect.

- 🔴🔥**AN INSTALL THAT NO-OPS SURFACES AS THE NEXT ASSERTION** — CI blamed the job (versioniq#246).

- 🔴🔥**A TEST THAT SKIPS ITSELF WITH `BUG:` IS AN UNFILED BUG**: pipelinq had 22, incl. 8 security → [self-skipping](reference_a-self-skipping-test-is-a-bug-report-nobody-reads.md). 🔑STRIP every skip and run; failures=live. ⚠️4 were MISDIAGNOSES: the FIXTURE defeated the guard.

- 🔴🔥**REGISTERING A NEWMAN COLLECTION IN `run-all.sh` DOES NOT MAKE IT RUN**: the workflow passes an explicit `COLLECTIONS` subset → [pw-ui-newman-api](feedback_playwright-ui-only-newman-api.md). 🔑grep the CI log for `Running domain: <yours>`.

- 🔴🔥**249 OF 343 E2E TESTS `did not run`**: the suite outgrew its own `globalTimeout`, so the tally describes a PREFIX → [e2e-outgrew-timeout](reference_the-e2e-suite-outgrew-its-own-global-timeout.md). 🔑read `did not run` FIRST; `retries:1` means red tests eat the budget.

- 🔴🔥**A TRUNCATED PLAYWRIGHT RUN LABELS 54 UNREACHED FILES `(N skipped, 0 executed)`**: passed/failed describe a PREFIX → [truncated-run](reference_a-truncated-playwright-run-reports-unreached-files-as-skipped.md). 🔑read `did not run`; `Timed out waiting 2280s`; workers 1→144, 4→309 verdicts.

### 2026-09-10: I merged an e2e assertion that had never executed once

dossiq#2322 shipped this, replacing two breadcrumb tests I had deleted:

```ts
await expect(page.getByText(caseTitle, { exact: true })).toHaveCount(1)
```

It would have FAILED on `development`. `CnObjectSidebar` renders
`:name="sidebarTitle"`, so an open sidebar prints the case title a second time
and the count is 2 **with the breadcrumb correctly absent** — red for a reason
that has nothing to do with what the test is about.

🔑 **A SCOPED TEST MUST NOT ASSERT A GLOBAL PAGE PROPERTY.** "The title appears
once" is a claim about the whole page; the test's business was one removed
element. Assert the thing the removed element uniquely contributed — here, a
node carrying BOTH the title and `aria-current="page"`, which only
`CnBreadcrumbs` produces:

```ts
await expect(
  page.locator('[aria-current="page"]').filter({ hasText: caseTitle }),
).toHaveCount(0)
```

🔴 **And the reason it reached `development` at all: BOTH of that PR's e2e jobs
were `cancelled`.** Not failed — cancelled by the concurrency queue, which in a
rollup is indistinguishable from a job that passed. I admin-merged on a rollup
showing no e2e failures, because there were no e2e RESULTS.
→ [[a-queued-check-is-absent-from-the-pr-rollup]]

🔑 **Before merging a PR whose e2e you have not read a tally from, check the JOB
conclusion, not the rollup:** `gh api repos/O/R/actions/runs/<id>/jobs` and look
for `cancelled`. I found the defect afterwards by READING `CnObjectSidebar` —
there was no run to find it for me. Fixed in dossiq#2331.

- 🔴🔥**4 RED E2E RUNS, 3 NEVER STARTED PLAYWRIGHT**: no tally, no `✘`, so `grep ✘` reads as "no failures" → [e2e-never-started](reference_a-red-e2e-job-that-never-started-playwright.md). 🔑`grep -c "Running .* tests using"`.

### 2026-09-10, the sequel: merging on a CANCELLED e2e shipped three broken tests

I admin-merged dossiq#2322 with its rollup showing no e2e failures. There were
no e2e RESULTS: both jobs had been `cancelled` by the concurrency treadmill,
which in a rollup is indistinguishable from a pass.

When the suite finally ran, that change had broken **three** tests — none of
them findable by any unit test, because all three are about what the rendered
page contains:

| test | why my change broke it |
|---|---|
| `the identity row carries no widget chrome of its own` | I made the identity a TITLED card, so it now has chrome by design |
| `the case shows its lead time, legal basis and archive nomination` | I MOVED the archival fields out of that widget into a new card |
| `an empty archive action date is shown empty, not hidden` | same move |

🔑 **A UI change that MOVES something between surfaces cannot be validated by
unit tests.** The manifest specs all passed — they assert the declarations, and
the declarations were exactly what I intended. What broke is the relationship
between two surfaces, which only a browser sees.

🔑 **So when e2e has not produced a tally, a UI-moving change is unverified, and
"CI is queued" is not a reason to merge it — it is the reason not to.**

### How to get a verdict when the branch runs keep getting cancelled

dossiq merges several times an hour; every `development` run is cancelled by the
next push, so there is genuinely no run to wait for. The way through:

    gh workflow run code-quality.yml --ref development

`code-quality.yml`'s concurrency block gives **push, dispatch and schedule each
their own lane** — its own comments record that this was fixed precisely so a
deliberately-requested run cannot be cancelled by the standing
`Sync to Beta` PR. A dispatched run completes where a push run never does.

⚠️ And a dispatch pins the sha it started on. Mine ran against a `development`
that was already three merges old by the time it finished, so its three failures
had ALREADY been fixed by someone else (#2355). Re-dispatch on the current head
before treating a dispatched result as the verdict.

### A FAILED Playwright run leaves tests UNRUN, and "1 failed" hides them (2026-09-11)

dossiq#2462's E2E tally was `336 passed, 1 failed, 1 flaky, 1 interrupted, **33 did not run**`, against `371 passed` on a green run. The failure truncated the suite. The agent had described the PR as "otherwise green" on the strength of the 336, when in fact **33 tests produced no evidence at all**.

🔑 **Read the whole tally, not the failure count.** `passed + failed` is not the suite. `did not run` and `interrupted` are unmeasured, and they render as nothing rather than as a warning. Compare the passed count against a known-green run of the same suite: 336 versus 371 is the tell.

🔑 A re-run lottery is worst here: re-running until green hides both the real failure AND the 33 unmeasured tests.

Same session, the sibling lesson on the failure itself: the test was not flaky, it was **marginal**. Every page-loading test in the file slowed 1.28 to 1.49 times on a busier runner; the one that failed was already at 44.4s of a 60s budget with three `page.goto()` hard loads carrying no explicit timeout. Raising the budget to 150s (as the fix does) keeps it green but preserves the property that a failure names no step. See [[six-playwright-workers-on-one-php-server-make-a-page-load-cost-20s]].

### 🔴🔥 `defaultTestSuite="Unit Tests"` HIDES ~2,020 TESTS FROM CI (openregister, measured 2026-09-11)

openregister's `phpunit.xml` declares four suites (Unit, Integration, Database,
Service) and sets **`defaultTestSuite="Unit Tests"`**. CI runs
`./vendor/bin/phpunit -c phpunit.xml` with no `--testsuite`, so it executes only
`tests/Unit`. CI's count, 19,839, is EXACTLY the local `tests/Unit` count, which
is the tell. Never executed by anything automated:

- `tests/Service`: 63 files, ~1,440 test methods
- `tests/Db`: 15 files, ~574
- `tests/Integration`: 3 files, ~10

They resolve services from `\OC::$server`, so outside a Nextcloud every test
errors in setUp. I first wrote "this file errors on development too, so it proves
nothing", which had the right conclusion and the WRONG reason, and had to correct
it on openregister#3618. The reason is that nothing runs it.

🔑 To check any repo: compare CI's reported test count with a local count of the
suite you THINK it runs. Equal to the Unit count means the others are dark.

🔑 Fleet survey: opencatalogi has the same `defaultTestSuite` exclusion; pipelinq
and decidesk declare an Integration suite WITHOUT a default, so theirs do run;
dossiq, hermiq, shillinq have only a Unit suite.

### A sibling app's broken lockfile reddens YOUR e2e (2026-09-12)

dossiq's three E2E shards failed, and the gate said `no Playwright HTML report found — skip discipline could not be measured`. **Neither the reporter nor the sharding was at fault.** Step `Build additional app frontends` failed because `npm ci` on the **decidiq** checkout exited `EUSAGE` on a desynced lockfile, so every later step was skipped and `Run Playwright tests` never ran at all.

🔑 **The e2e job installs sibling apps; their `npm ci` runs before your tests.** A neighbour's dependency breakage presents as your suite failing, and the loudest message in the log describes the *consequence* (no report) rather than the cause (no run). Read which STEP failed first, not the most alarming annotation.

⚠️ That gate is `continue-on-error` when `e2e-skip-blocking` is unset, and its step conclusion reads `success` while its log ends `exit 1`. So it complained truthfully and could not redden anything.

### `composer check:strict` exiting 127 is a check that did not run

Exit **127** is "command not found" — here a missing `vendor/`. It reads as a red verdict and is not one. After `composer install` the same command ran for real and caught a genuine failure (a test pinning a schema version). 🔑 **Distinguish "the tool failed" from "the tool found something": 126/127 are the shell telling you it never started.** Sibling of the 300s composer timeout that reports a red with no finding attached.

## Linters and tools that checked nothing

- 🔴🔥**ONE TOOL GREEN IS NOT THE MIGRATION VERIFIED** → [one-tool-green](reference_one-tool-green-is-not-the-migration-verified.md).

- 🔴🔥**A LINTER WITH NO CONFIG LINTS *NOTHING* AND EXITS 2**: eslint 10 + legacy `.eslintrc.cjs`; versioniq's Vue/TS layer unchecked, 266 problems hidden → [eslint-no-config](reference_a-linter-with-no-config-lints-nothing-and-looks-like-a-lint-failure.md). 🔑read the log, not the count.

- 🔴**A BORROWED `node_modules` FABRICATES A DEFECT**: nc-vue 2.27.2 vs declared ^2.32.0 rendered an EMPTY Reports page → [borrowed-modules](reference_a-borrowed-node-modules-fabricates-a-defect.md). 🔑lint only; `npm ci` to build or run.

- 🔴🔥**`eslint src` NEVER LINTED `tests/` OR `scripts/`: ~3,900 hidden errors** → [lint-src-only](reference_eslint-src-never-linted-tests-and-scripts.md).

- 🔴🔥**A SUITE THAT FAILS TO *LOAD* REPORTS ZERO FAILING TESTS**: `eslint --fix` over `tests/` rewrote 18 `var mock*` to let/const, killing hoisted `jest.mock` factories (TDZ), and the run said `7878 passed` while **42 tests had stopped existing** → [lint-src-only](reference_eslint-src-never-linted-tests-and-scripts.md). 🔑compare the TOTAL to the baseline, never the failure count; `--fix` also REPAIRED the deliberately-invalid fixtures a preset spec lints.

- 🔴**PHPUnit's `TestCase` MAKES `run()` AND `output()` FINAL**: a helper named for one is a FATAL, not a red test — hit 3× → [testcase-finals](reference_phpunit-testcase-has-several-final-methods.md).

## Green locally, red in CI

- 🔑**THE COVERAGE RATCHET REPRODUCES LOCALLY** (pcov in a throwaway `php:8.3-cli`) → [coverage-ratchet](reference_reproduce-the-coverage-ratchet-locally.md).

- 🔴🔥**THE UNFIXED SPEC PASSED LOCALLY 39/39 TOO**: a CI-only race; local runs cannot separate fixed from broken → [local-green-worthless](reference_the-unfixed-spec-passed-locally-39-of-39-too.md).

### 🔴 GREEN LOCALLY, RED IN CI: NEXTCLOUD'S XXE GUARD NULLS libxml's ENTITY LOADER (openregister#3635, 2026-09-11)

An XSD-validation test passed locally (14/14) and failed on EVERY data set in CI:

    Failed to load external entity because the resolver function returned null
    Failed to parse the XML resource '.../lib/Resources/mdto/MDTO-XML1.0.1.xsd'.

CI runs the unit suite inside a BOOTED Nextcloud (the bootstrap finds an installed
server), and Nextcloud's XXE protection installs `libxml_set_external_entity_loader`
returning null for everything. So `DOMDocument::schemaValidate($path)` cannot even
read a schema file from local disk. Locally nothing was booted, no loader, pass.

🔑 Any PHP that makes libxml fetch a file (schemaValidate by path, `xs:import`,
`xs:include`, DTDs) behaves differently inside Nextcloud than in a bare PHPUnit
run. Use `schemaValidateSource(file_get_contents($xsd))`; for imports, a SCOPED
loader that allows only the vendored directory and is restored in `finally`.
Never re-enable external entities globally: the guard is right.

🔑 Make the test carry the condition with it: install a null loader in setUp and
restore in tearDown, so a local run cannot pass for the wrong reason again.
Same shape as [[pkill-by-name-kills-other-sessions-runs]]'s lesson in reverse:
the environment you test in is not the one that runs.

### The risky-test rule cannot fire without a coverage engine (2026-09-12)

Why dossiq's suite was green locally and exit 1 in CI, established from PHPUnit's own source rather than by hypothesis: `vendor/phpunit/phpunit/src/Framework/TestRunner.php:187` puts the whole `UnintentionallyCoveredCodeException` path inside `if ($collectCodeCoverage) {`. With `beStrictAboutCoverageMetadata="true"` and `failOnRisky="true"` in `phpunit.xml`, CI installs xdebug and passes `--coverage-clover` so the rule fires; a dev box with neither xdebug nor pcov cannot produce the verdict at all.

🔑 **"Green locally, red in CI" on an identical tree is usually a DIFFERENT RULE SET, not different data.** Check whether the rule that fired can even run locally before hypothesising about environment or fixtures. Related: [[hub_ci-lies]].

- 🔴🔥**FIVE WAYS A LOCAL GREEN IS RED IN EVERY CI CELL** (libxml loader, risky-under-coverage, stub-resolved double drift, reflection-built promoted props, anchored row locator) → [[a-green-local-suite-that-ci-reddens-five-ways]]. 🔑found turning 21 apps green 09-16.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (30)

- [[a-borrowed-node-modules-fabricates-a-defect]]: Symlinking a sibling checkout's node_modules gives a different nc-vue version and invented an "empty Reports page" defect that did not exist.
- [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]]: A code comment asserting the gap is covered somewhere else is never checked, and it is what lets a gap survive for months
- [[a-detached-runner-looks-dead-through-its-wrapper-pid]]: A run launched with setsid/nohup reports the WRAPPER's PID; that shell exits at once, so `kill -0 <pid>` says dead while the real runner keeps measuring — and a \"rerun\" then doubles the work
- [[a-fixture-that-never-starts-skips-two-thirds-of-a-suite]]: app-versions' e2e reported \"22 passed\" while 66 of 98 tests skipped because the forge fixture was never started in CI — the tally reads as a pass.
- [[a-green-local-suite-that-ci-reddens-five-ways]]: Five ways a PHPUnit/E2E suite reads green locally and red in CI, all found in the 2026-09-15/16 fleet green-up: libxml loader, risky-under-coverage, stub-resolved double drift, reflection-built promoted properties, anchored row locators
- [[a-guard-cited-as-authority-that-never-ran]]: hydra's test-flow-definitions.sh had ZERO CALLERS while three flow definitions cited it BY NAME as the thing preventing their drift. The citations were the evidence people trusted — so the guard's absence was invisible precisely because it was well documented.
- [[a-linter-with-no-config-lints-nothing-and-looks-like-a-lint-failure]]: eslint 10 with only a legacy .eslintrc.cjs exits 2 having linted zero files, and the red CI cell is indistinguishable from ordinary lint findings
- [[a-merge-script-that-counts-phpunit-failures-merges-when-phpunit-never-ran]]: The thematiq coordinator's merge.sh compared PHPUnit failures by name against a baseline; when another session's disk cleanup emptied the clone's vendor/, PHPUnit never ran, zero failures matched, and two PRs merged with their PHP tests unrun.
- [[a-mounted-checkout-inherits-the-host-repos-tsconfig]]: An app checkout mounted inside the Nextcloud server tree had no tsconfig of its own, so vite/oxc walked up into workspace/server/tsconfig.json, which extends an unresolvable @vue/tsconfig; every .ts spec died before collection while the run still printed \"1680 passed\".
- [[a-red-e2e-job-that-never-started-playwright]]: four consecutive decidiq development push runs showed E2E failure, but the first three never started Playwright at all, and the fourth revealed a spec polluted by an earlier spec's example-set import
- [[a-reused-clone-tests-against-a-stale-node-modules]]: A resumed lane ran JS tests and build in a reused clone whose node_modules held nextcloud-vue 2.0.5 while the lock pinned 2.175.0, and called the failures inherited (5 Nov 2026); npm ci and check the installed version before any JS verdict
- [[a-self-skipping-test-is-a-bug-report-nobody-reads]]: pipelinq carried 22 tests that markTestSkipped with a BUG message instead of failing; stripping every skip and running is the one measurement that separates live bugs from stale claims, and 4 of the 22 were misdiagnoses whose \"fix\" would have shipped a bug.
- [[a-skip-cannot-tell-absent-from-broken]]: test.skip(!row) answers 'never seeded' and 'the seeder should have made this and didn't' the same way, and reports the second as a pass
- [[a-test-directory-that-differs-only-by-case-is-never-collected]]: phpunit.xml collecting ./tests/unit does not collect ./tests/Unit on a case-sensitive filesystem, so a whole directory of green tests silently never runs
- [[a-test-stub-extending-ocp-in-the-early-bootstrap-glob-runs-zero-tests]]: stackiq CI ran ZERO unit tests on every PR for a while: a stub extending OCP\\EventDispatcher\\Event sat one level under tests/Stubs, the early glob loaded it before lib/base.php, and every leg died in the bootstrap (fixed stackiq#1213)
- [[a-test-ts-file-under-tests-e2e-is-collected-by-playwright]]: Playwright collects any *.test.ts or *.spec.ts under its testDir, so a unit test placed in tests/e2e breaks collection and the job reports Total: 0 tests in 0 files
- [[a-truncated-playwright-run-reports-unreached-files-as-skipped]]: Playwright hitting globalTimeout labels never-reached spec files "(N skipped, 0 executed)", which reads as deliberate skipping rather than a truncated run.
- [[aborting-a-test-bootstrap-on-a-mid-boot-failure-reddens-a-green-suite]]: Making a test bootstrap exit(1) when lib/base.php throws part-way turned all six PHPUnit legs red on humaniq, a suite that passes. The installed-tree check is the real guard; a mid-boot failure must warn and continue.
- [[collecting-a-spec-is-not-running-it]]: playwright test --list proves a spec parses and nothing else; running the ADR-114 chrome specs for the first time failed 8 of 11 across two apps.
- [[eslint-src-never-linted-tests-and-scripts]]: The fleet's lint script was `eslint src`, hiding ~3,900 errors in tests/ and scripts/; two config defects caused most of them.
- [[one-tool-green-is-not-the-migration-verified]]: Removing hydra-gates' psr-4 prefix was verified against PHPUnit in both directions and shipped — psalm and phpstan resolve types differently and went red on three apps.
- [[phpunit-testcase-has-several-final-methods]]: PHPUnit's TestCase makes run(), output() and more final — naming a helper after one is a FATAL error, not a failing test
- [[pkill-by-name-kills-other-sessions-runs]]: A subagent's `pkill -9 -f playwright` killed another session's e2e run and the shared playwright-mcp service (2026-09-11). Kill by PID only.
- [[reproduce-the-coverage-ratchet-locally]]: the CI coverage guard's \"coverage dropped by N%\" can be reproduced exactly on this machine with pcov in a throwaway php container, turning a guess about which lines to test into a measurement
- [[running-a-subdirectory-is-not-running-the-suite]]: Verifying a repair-step change with phpunit on tests/Unit/Repair/ passed 118 green and merged a PR that broke 13 tests elsewhere in the same app.
- [[simplexml-load-file-fails-inside-nextcloud]]: simplexml_load_file('appinfo/info.xml') returns FALSE inside a booted Nextcloud (null external entity loader); tests reading info.xml pass locally and fail in CI. Use simplexml_load_string(file_get_contents(...))
- [[the-e2e-suite-outgrew-its-own-global-timeout]]: dossiq's E2E run reports 27 failed and 56 passed out of 343, and the number that matters is the 249 that never ran because the suite hit its own globalTimeout
- [[the-unfixed-spec-passed-locally-39-of-39-too]]: A CI-only e2e race where running the suite locally proves nothing, because the broken version passes too; only forcing CI's ordering separates them.
- [[two-test-collectors-with-opposite-exclusions]]: Moving a spec out of one runner's directory moves it into another runner's, because jest and playwright exclude each other's homes by name
- [[worktree-with-symlinked-vendor-loads-the-main-clones-classes]]: A git worktree whose vendor/ is a symlink to the main clone's vendor runs the MAIN clone's classes (composer's autoloader resolves paths through the symlink): tests pass or fail against the wrong code. Copy vendor instead (30 Oct 2026)

<!-- MEMBERS:END -->
