---
name: hub_ci-local-verdicts
description: "How a command run locally or a CI log reports the wrong verdict: piped exit codes, PHPUnit risky output without a coverage driver, tool environments and caches that change the answer, gate-runner verdicts"
metadata:
  type: reference
  node_type: hub
  hub: hub_ci-lies
  visibility: public
---

# Exit codes, logs and local tool runs

**Belongs here:** memories about trusting the verdict of a command: exit codes and pipes, PHPUnit output and the missing coverage driver, tool runs whose environment (cache, bootstrap, cwd, HOME, npm config, timeout) decided the answer, and how the gate runner reports a run.

**Not here:** which GitHub run or check row you read → [[hub_ci-run-state]] · a stale checkout or version → [[hub_ci-stale-world]] · gate mechanics where a missing gate reads as success → [[dead-gates]]

## Exit codes and pipes

- 🔴🔥**`cmd | grep | head -30` SIGPIPE-KILLS THE RUN AND REPORTS `head`'s EXIT 0**: check:strict died in `lint` and read as a clean pass → [head-sigpipe](reference_head-on-a-pipeline-sigpipes-the-command-and-reports-zero.md). 🔑redirect to a file, capture `$?`, THEN grep; look for the VERDICT LINE.

- 🔴🔥**`composer run check:strict` EXITS 0 WHEN COMPOSER'S 300s TIMEOUT CUTS THE CHAIN**: later stages never ran → [check-strict-timeout](reference_composer-check-strict-exits-0-when-its-300s-timeout-cuts-it-short.md). 🔑run stages individually or `COMPOSER_PROCESS_TIMEOUT=0`.

- 🔴🔥**I VERIFIED "phpcs CLEAN" FROM `| tail -20`**: that is the last TWO FILES, not a verdict; the real error sat 600 lines up → [lint-tail](reference_verifying-a-linter-by-its-tail-reads-the-last-two-files.md). 🔑exit code with `ignore_warnings_on_exit 1`, scoped to what CI scans.

### 2026-09-05 — `run-helper-suites.sh` prints FAILED SUITES and still exits 0
The harness reported **exit 0** while its own summary block read `FAILED SUITES: test_gate_45_to_55_acceptance.sh`. **Here the summary is the honest signal and `$?` is the liar** — the exact inverse of [[read-the-exit-code-not-the-summary-line]], which was written after eslint printed `0 errors` and exited 2, and phpunit printed `OK` and exited 1.

🔑 So the rule is not "trust the exit code" — it is **"the two must agree, and a disagreement is the finding"**. When they diverge, work out which one the harness actually computes rather than picking the one that matches your hopes. Read both, every time.

- 🔴🔥**`composer phpmd` IS OOM-KILLED ON ALL OF `lib/` AND CALLS IT A PASS** → [phpmd-oom-pass](reference_composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass.md). 🔑sweep per dir; never echo a summary the loop cannot justify.

🔴🔥**`cmd 2>&1 | tail -30; echo $?` REPORTS `tail`'s STATUS, NOT `cmd`'s.** A
genuine prettier exit 1 printed as `format exit=0`, with the `[warn]` lines
sitting in the output that had just been read. The check reddened `development`
after the merge.

🔑 **Redirect to a FILE, or read `${PIPESTATUS[0]}`. Never pipe a command whose
exit code you intend to trust.** In the same session the six
`composer check:strict` legs were redirected to files and their exit codes were
real; only the piped one lied. **An instrument that lies, built by the person
reading it.**

⚠️ Same session, adjacent: a poller matched on `hydra-gates` while the CI job is
named `quality / Hydra Gates`. The regex never matched, the loop ran its full
duration and exited **0**. **A poller that watched nothing exits exactly like one
that watched and found everything green.**

⚠️ And `git checkout <sha> -- <path>` **stages** the old file, so a mutation
check can leave the pre-fix version in the index while the worktree holds the
fix. Tell with `git diff HEAD --stat`; clear with `git restore --staged`.

### A pipe ate the verdict, and I read `tail`'s exit code as the gate's (2026-09-13)

Ran the hydra gates scoped to a diff as:

```sh
bash run-hydra-gates.sh --scope-to-diff 2>&1 | tail -30
```

The captured output ended:

```
[hydra-gates] 4 gate(s) failed

[exited with code 0]
```

Both halves of that are traps, and they point opposite ways:

1. 🔑 **`exit 0` was `tail`'s.** In a pipeline the shell reports the LAST command's status, so the runner's own verdict was discarded. `set -o pipefail` or `${PIPESTATUS[0]}` is the fix; writing to a file and reading `$?` on the bare command is the simpler one.
2. 🔑 **`tail -30` threw away the finding lines.** The gate names each failure as it goes and prints only a tally at the end, so a tail shows the count and none of the content. I could see that four gates failed and not which, which is precisely the thing I needed in order to say whether the failures were mine or inherited.

⚠️ Second pipe-shaped measurement error the same day, after [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]]: asked a tool for a SUBSET of its output and then reasoned about the WHOLE run. Redirect to a file, read the exit code off the bare command, then grep the file.

Related: [[the-instrument-answers-about-something-adjacent]], [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]], [[diff-check-gates-skip-without-hydra-gates-home]].

## PHPUnit output, risky tests and the missing coverage driver

- 🔴🔥**PHPUNIT RED ON 6 CELLS, *ZERO* FAILURES**: strict-coverage RISKY needs a coverage driver, so local is green → [risky-only-with-coverage](reference_phpunit-goes-red-on-risky-only-when-coverage-runs.md). 🔑verify statically.

- 🔴🔥**NAMING AN ANNOTATION IN DOCBLOCK PROSE MAKES IT ONE**: "Declared with @uses" parsed as an EMPTY `@uses`, job red → [annotation-in-prose](reference_naming-an-annotation-in-docblock-prose-makes-it-an-annotation.md). 🔑`--no-coverage` sees neither this nor risky tests.

### 🔴🔥 THERE IS NO COVERAGE DRIVER ON THIS BOX, SO `beStrictAboutCoverageMetadata` CANNOT FAIL LOCALLY

Confirmed 2026-09-09 on the dev box **and inside the nextcloud container**: no
pcov, no xdebug, no `phpize`, no sudo to add one. Without a driver PHPUnit has
nothing to measure, so it reports **no risky test and exits 0** regardless.

    ./vendor/bin/phpunit   → OK, 3356 tests, exit 0      ← locally, always
    CI                     → "OK, but there were issues!" … exit 1

**A local green says nothing at all about this check.** Four separate changes hit
it in one night; each cost a CI round trip because the author had "verified"
locally first.

🔑 **Declare every class a test drives**, in `@covers` or `@uses`, because you
cannot check it here. The trap is indirect execution: a controller test that
drives `create()` also runs whatever traits its PARENT composes. One case was
`DrcController extends ZgwController`, which composes `NormalisesObjectRows`, so
the trait had to be declared even though the test never names it.

⚠️ The fastest fix when a cell reddens is to read the cell, not to guess the
class: it prints `This test executed code that is not listed as code to be
covered or used:` and then names it. My "it will be the strict coverage thing"
guess was right about the check and wrong about the class.

🔴🔥**TWO INVERSE WAYS A RUN LIES ABOUT ITS OWN COMPLETION**, both hit by ONE
agent in ONE session on 2026-09-09:

1. **A GREEN EXIT CODE FROM A CHECK THAT COULD NOT HAVE FAILED.** `composer
   test:all` exited **0** honestly, while all six CI PHPUnit legs printed `OK,
   but there were issues!` and exited 1 on `Risky: 5`.
   `beStrictAboutCoverageMetadata` + `failOnRisky` **only engage when a coverage
   driver is loaded**, and the box had neither xdebug nor pcov. Reading `$?` was
   necessary and NOT sufficient.
2. **A PASS COUNT FROM A RUN THAT WAS KILLED.** `SUITES_EXIT=124` is `timeout`
   terminating the run, not a verdict. The agent reported "87 suites passed so
   far, no failures" and nearly opened a PR on it.

🔑 **The question underneath both: *could this run have gone red for the reason I
care about, and did it reach the end?*** Counting `PASS` lines answers neither.

⚠️ Corollary seen the same day: a suite that **refuses to run** can be correct.
`test_gate_45_to_55_acceptance.sh` exits 2 when `ajv` is unresolvable, because
gates 22 and 53 fail closed without it and running anyway would report four
gate-53 defects that do not exist. Declining to emit a false verdict is the
wanted behaviour; treat it as a missing measurement, not a failure to suppress.

### A green suite exiting 1, and the header I never read (2026-09-12)

dossiq CI showed all six PHPUnit legs red. I grepped the log for `^[0-9]+\)` entries, found two, and reported **two failing tests** to Ruben and to an agent, with a hypothesis about mapping state differing between local and CI.

The line directly above them read **`There were 2 risky tests:`**, and the tally read `OK, but there were issues! Tests: 3931, Assertions: 21636, Skipped: 1, Risky: 2`. **Zero failures.** The exit 1 came from `failOnRisky="true"` plus two tests executing code they do not declare.

🔑 **PHPUnit numbers failures, errors, warnings, risky tests and skipped tests in the SAME `1) Class::method` format.** The only thing that distinguishes them is the header above the block. A grep for the numbered lines cannot tell them apart, and will confidently hand you the wrong category.

🔑 **It also explains the local/CI divergence for free, which my hypothesis did not.** The risky-test rule only fires **when coverage is enabled**: CI enables it, a local `check:strict` generally does not. So "green locally, red in CI" here is not an environment difference in the data, it is a different PHPUnit rule set. Before inventing an environment hypothesis, check whether the rule that fired even runs locally.

⚠️ Read the **tally line** (`OK, but there were issues!` versus `FAILURES!`) and the **block header**, not the numbered entries. Related: [[read-the-exit-code-not-the-summary-line]] · [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]].

- 🔴🔥**A RED UPSTREAM OF THE SUITE REPORTS NOTHING ABOUT THE SUITE** (2026-09-19, dossiq#3023/#3036) → [upstream-red](reference_a-red-upstream-of-the-suite-reports-nothing-about-the-suite.md). Six PHPUnit cells were red all programme with **zero tests run**: a four-class constructor-injection ring made `occ app:enable` die of stack exhaustion, so every cell failed in SETUP. 🔑grep the log for `Tests: N` before believing any claim about which tests fail. Peeled in three layers, each hidden by the last: install crash → stub drift against a live OpenRegister → **186 risky tests exiting 1 while the summary reads `Failures: 0`** (`beStrictAboutCoverageMetadata` + `failOnRisky`, invisible locally without a coverage driver). Read WHICH STEP failed, never the job's conclusion.

- 🔴🔥**A PHPUnit `There were N risky tests:` BLOCK READS EXACTLY LIKE A FAILURE LIST.** I read one as
  `27+ failures` and sent a lane after a "proven regression" that did not exist; I then nearly repeated it
  on a second PR the same hour. Both logs had **zero** `FAILURES!`, `Failures:` or `Errors:` in 16,271 and
  3,965 lines, and the base reported the same 87 risky. The real failure in both was the **coverage guard**,
  the last step of the same job. 🔑 Count failure BANNERS and read the `Tests: …` summary line for
  `Failures:`/`Errors:`; the numbered list under a heading is not a result. A job named "PHPUnit" can fail
  on a step that is not PHPUnit. See [[phpunit-discards-coverage-for-a-test-that-touches-an-unlisted-class]].

## Tool runs whose environment decided the answer

- 🔴🔥**THE ENVIRONMENT DECIDED THE ANSWER**: richer than prod → [richer-env](reference_a-verification-environment-richer-than-production.md) · scratch probe drops repo config → [scratch-probe](reference_a-scratch-dir-probe-omits-the-repo-config-that-decides-the-answer.md) · `--legacy-peer-deps` uninstalls peers → [npm-peers](reference_npm-peer-resolution-traps.md) · `composer audit` reads `vendor/` → [audit-vendor](reference_composer-audit-reads-vendor-not-the-lock.md).

- 🔴🔥**A SYMLINKED `vendor/` MAKES A WORKTREE TEST THE *MAIN* CHECKOUT**: with-fix and without-fix both green → [symlinked-vendor](reference_a-symlinked-vendor-dir-tests-the-other-checkout.md). 🔑copy+`dump-autoload`.

- 🔴**A SYMLINKED `node_modules` TURNS A FIRST-PARTY SWEEP INTO A FALSE RED**: rollup mirrors deps to `dist/esm/<abs path>/node_modules/...`, past a filter that excludes one prefix, so ajv and leaflet read as ours → [symlinked-node-modules](reference_a-symlinked-node-modules-turns-a-first-party-sweep-into-a-false-red.md). 🔑read WHICH files it named.

- 🔴🔥**A PHPMD FINDING THAT SURVIVES THE FIX IS PDEPEND'S 7.3GB `~/.pdepend` CACHE**: narrow and wide scans of the SAME file disagreed → [pdepend-cache](reference_pdepends-cache-reports-a-complexity-you-already-fixed.md). 🔑`rm -rf ~/.pdepend`.

- 🔴🔥**vue-styleguidist COMPILES EVERY ```js FENCE IN A COMPONENT'S `.md`**: a doc snippet opening `async onConfirm(a, b) {` killed Deploy Dev Styleguide with a bare `SyntaxError (1:15)`, naming no file → [styleguide-fences](reference_the-styleguide-executes-js-fences-in-a-component-md.md). 🔑```js static; attribute it via `documentation-dev.yml` run history, and note `npm run build` there exits **127** without its own install.

- 🔴🔥**vue-styleguidist EXECUTES EVERY BARE ```js FENCE IN A `.md`** → [styleguide-fences](reference_the-styleguide-executes-js-fences-in-a-component-md.md). 🔑```js static; fix ALL 7 at once (ONE error/build); push-only, so validate via `gh workflow run --ref <branch>`.

- 🔴🔥**A GATE RUN FROM THE WRONG CWD, A STRIPPED TREE, OR WITHOUT `node_modules` ANSWERS CONFIDENTLY AND WRONGLY**: 3 false fleet verdicts in one session → [gate-input-shape](reference_a-gate-run-from-the-wrong-cwd-or-a-stripped-tree-answers-confidently-and-wrongly.md). 🔑`cd $app && node ... .`; UNIFORMITY is the tell.

- 🔴🔥**`npm run <s>` EXITS 0 WHERE BARE `node <s>` EXITS 1**, same command: npm injects `npm_package_*` a probe build needs → [npm-run-vs-node](reference_npm-run-and-bare-node-give-different-verdicts.md). 🔑the BARE run lies, alarmingly.

- 🔴🔥**A PER-FILE psalm RUN CANNOT REPORT A STALE BASELINE**: `UnusedBaselineEntry` needs the WHOLE tree, so file-by-file verification is green and the push is red → [per-file-psalm](reference_a-per-file-psalm-run-cannot-report-a-stale-baseline.md).

- 🔴🔥**TWO PLAYWRIGHT CONFIGS SHIPPED ON PURPOSE; CI READS `tests/e2e/playwright.config.ts`** → [two-configs](reference_this-repo-has-two-playwright-configs-and-ci-reads-the-other-one.md) · [wrong-config](reference_the-config-you-raised-is-not-the-one-ci-reads.md).

- 🔴🔥**AN UNPINNED XDEBUG ALPHA MADE EVERY openregister PHPUnit LEG TIME OUT** (3→39 min, 09-10): a cancel at 45m is the CAP, not a result → [xdebug-alpha](reference_xdebug-alpha-made-phpunit-time-out-fleet-wide.md). 🔑read job durations before re-running.

- 🔴🔥**`--bootstrap` OVERRIDES the one `phpunit.xml` DECLARES, and the wrong one INVENTED 109 failures** I read as regressions for most of a day; the right one gives 18 inherited errors → [wrong-bootstrap](reference_the-wrong-phpunit-bootstrap-manufactures-failures.md). 🔑run the same paths against the OTHER bootstrap BEFORE calling anything a regression.

- 🔴**A SPARSE CLONE DROPPED `.npmrc` (legacy-peer-deps) SO 8 REPOS 'FAILED' npm ci** → [sparse-npmrc](reference_a-sparse-clone-drops-npmrc-and-npm-resolves-differently.md). 🔑config files change the answer; `--dry-run` re-resolves.

- 🔴**NC 34 CORE INSTALLS A NULL LIBXML ENTITY LOADER (`OC::init`)**: `simplexml_load_file()` fails under a booted NC 34; I first blamed launchpad, which only repeats it → [nc34-entity-loader](reference_launchpad-null-entity-loader-breaks-simplexml-load-file-in-every-app.md). 🔑Reflection names the LAST setter; grep core of the RUNNING version.

- 🔴**`HOME=<lane>` TO ISOLATE CACHES BREAKS NESTED `composer`**: check:strict "failed" with zero checks run, twice → [home-override](reference_overriding-home-for-cache-isolation-breaks-the-composer-wrapper.md). 🔑PATH shim to the phar + HOME/TMPDIR; read per-section lines.

- 🔴**A BUILD IN A HARD-LINKED TREE OVERWRITES EVERY LINKED COPY** (another session's clone got our dossiq build) → [hardlink-build](reference_a-build-in-a-hard-linked-tree-writes-into-every-linked-copy.md). 🔑`find js -links +1` first; rm outputs before building.

- 🔴**AN `occ` CONFIG WRITE IS INVISIBLE TO WEB PAGES FOR 3 s** (NC34 AppConfig local cache): faked a theme leak → [occ-3s](reference_occ-config-write-is-invisible-to-web-for-3-seconds.md). 🔑wait >3 s after occ before a live look.

- 🔴🔥**`/tmp/phpstan` AND `~/.pdepend` ARE SHARED BY EVERY CLONE**: six parallel `check:strict` runs handed each other 1000+ phantom errors and a stale complexity → [shared-caches](reference_shared-analyser-caches-lie-under-parallel-lanes.md). 🔑per-lane tmp dirs or serialise; cold-cache phpmd on openregister = 1,110 unbaselined findings. (moved from MEMORY.md 2026-10-11)

## Gate runner verdicts, numbers and scopes

- 🔴🔥**THE FIX A CHECKER SUGGESTS CAN BREAK A *PASSING* GATE** → [gate-tension](reference_the-obvious-fix-for-one-gate-breaks-a-passing-one.md). 🔑**baseline EVERY gate before/after; never trade a passing gate for a red one.**

- 🔴🔥**A GATE CAN PASS WITHOUT JUDGING ANYTHING**: *not applicable* measured nothing → [no-delta-base](reference_the-gate-runner-judges-nothing-without-a-delta-base.md) · it only WARNS → [warn-not-check](reference_a-verification-step-that-only-warns-is-not-a-check.md) · an `optional` step with no anchor is skipped → [step-skipped](reference_an-optional-walkthrough-step-with-no-anchor-is-skipped.md) · it reads SOURCE, not the runtime artefact → [source-vs-artifact](reference_a-check-that-reads-the-source-cannot-see-the-artifact.md). 🔑a GREEN job is not proof its gate RAN.

- 🔴🔥**A GATE CAN PASS WITHOUT JUDGING ANYTHING**; its PROSE ≠ its PREDICATE → [gate-prose](reference_a-gate-message-that-describes-the-wrong-comparison.md) · [hub_ci-lies.md](hub_ci-lies.md) · satisfying it ≠ reaching users → [dated-before-its-users](reference_a-shipped-step-dated-before-its-users-reaches-nobody.md) · my gate tripped the gate-suite → [gate-tripped-me](reference_my-own-gate-tripped-the-suite-that-catches-gates.md).

- 🔴🔥**A RENAME DETONATES EVERY DIFF-SCOPED GATE AT ONCE** → [rename-gates](reference_a-rename-detonates-every-diff-scoped-gate.md).

- 🔴🔥**A SHARED ICON VOCABULARY COLLIDES ON ENGLISH WORDS**: gate-60 maps a schema TITLE, so `application` (software) hit 4 apps' JOB applications → [icon-collision](reference_a-shared-icon-vocabulary-collides-on-english-words.md). 🔑the schema's own description settles it; ⚠️an unregistered icon renders NOTHING.

- 🔴🔥**A FREE GATE NUMBER CAN BE TAKEN WHILE YOUR BRANCH IS OPEN**: 104 was free at cut, `reports-one-page` landed on it first → [gate-number-race](reference_a-free-gate-number-can-be-taken-while-your-branch-is-open.md). 🔑renumber by gate NAME (16 hits on `104`, only 4 mine); the acceptance matrix wants a planted/clean bundle, a checker suite does NOT satisfy it.

- 🔴🔥**A GATE ESCAPE HATCH WITH A CLOSED CATEGORY LIST IS A FIX INSTRUCTION** → [closed-vocabulary](reference_a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction.md).

### 2026-09-05 — two sessions both minted gate-109, and the loser became invisible
`seed-required-slugs` (#691) and `migration-version-bump` (#690) were cut from the same `main` minutes apart, each read "108 is the highest", and **nothing reserves a gate number at authoring time**. Both merged; `main` went red on `check_gate_numbers_unique.sh`.

Not cosmetic: the declared inventory is grepped **first-declaration-wins**, so 109 resolved to `seed-required-slugs` and the other gate was **invisible to the COVERAGE tally and the acceptance ratchet**. Its own acceptance suite greps `[gate-109]`, read the *other* gate's line, and reported five failures about a gate it does not test. Tagging that sha would have shipped a gate the fleet could not count.

🔑 The repair rule, recorded in that checker's own header from a previous collision: **move exactly one gate — the later merge — and read the free number out of the MERGED runner, not either branch.** The earlier attempt made things worse because two sessions each moved a *different* gate to the same free number.
🔑 Before authoring a gate on a shared repo, check for an open PR claiming the next number; `main` being clean when you start proves nothing.

- 🔴**THE COVERAGE GUARD FAILS ON *DELETING* WELL-TESTED CODE**: deletion-neutral neutralises whole FILES, not methods cut from a surviving one → [coverage-deletion](reference_the-coverage-guard-flags-deleting-well-tested-code.md). 🔑prove with pcov; don't pad unrelated tests.

- 🔴🔥**DIFF-SCOPED GATES OPENED 19 OF 77; CI RUNS ALL AND FAILED** → [gate-scope](reference_diff-scoped-gates-opened-19-of-77.md). 🔑drop `--scope-to-diff` but KEEP `HYDRA_GATE_BASE_REF`, or gate-53's orphan half stays advisory.

### A check not listed in `frontend-checks` runs nowhere (2026-09-06)

→ [a-check-not-listed-in-frontend-checks-runs-nowhere](reference_a-check-not-listed-in-frontend-checks-runs-nowhere.md)

hermiq's `check:companion-bundle` was written, committed, and never added to the
`frontend-checks:` array in `code-quality.yml`. Nothing ran it. Its budget was **33%
over** (531 KB against 400 KB) with every gate green. 🔑 Diff `frontend-checks:` against
`package.json`'s `check:*` scripts. Each leg is a fresh checkout + `npm ci` and nothing
else, so a check reading built output must build it in the SAME script.

### The five DELTA gates report NOT APPLICABLE without a base (2026-09-06)

→ [the-five-delta-gates-report-not-applicable-without-a-base](reference_the-five-delta-gates-report-not-applicable-without-a-base.md)

Gates **16, 29, 47, 48, 61** judge what a change TOUCHES. `BASE_REF` starts EMPTY by
design, so without `--base` they report NOT APPLICABLE and the run exits 0. Measured on
hermiq #772: local said **ALL 76 APPLICABLE GREEN**, CI said **gate-16 FAIL, 81
applicable**. 🔑 The COVERAGE COUNT is the tell, not the verdict. Reproduce with
`--base origin/development`. Also extract the gates at `origin/main`
(`git archive origin/main hydra-gates | tar -x`): a checkout 43 commits behind invented
two manifest failures on a step byte-identical to development's.

- 🔴🔥**THE COVERAGE GUARD JUDGES THE CHANGED FILES AGAINST THEIR OWN BASE**, so a 100% base fails ANY untested new line (4 rounds: 83→93→96→99.7% all FAIL) → [coverage-guard](reference_the-coverage-guard-judges-changed-files-against-a-100-percent-base.md). 🔑DOWNLOAD the run's clover artifact; guessing cost 3 pipelines.

- 🔴**A COVERAGE-DELTA JOB RUNS THE SUITE AT THE MERGE BASE TOO**, so a PR fixing a broken base stays red until it merges; the tell is a line number from the OLD file → [baseline-replay](reference_a-baseline-run-replays-the-base-commits-own-failure.md). 🔑confirm the failing run tests YOUR code first.

- 🔴**`run-hydra-gates.sh` WITHOUT `--base` REPORTS EVERY GATE `NOT APPLICABLE`**, which a lane read as
  green; with `--base origin/development` the same tree ran 81 gates and two failed. 🔑 Pass
  `--base origin/development` and count how many gates RAN. The hub's one sentence again: a check that did
  not run looks exactly like one that passed.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (60)

- [[a-check-strict-verdict-needs-an-undisturbed-run-and-its-pass-fail-line]]: A composer check:strict result only counts when the run was left alone (not backgrounded with a bare &, no branch switch or edit under it) and you read its final pass/fail line, not the PHPUnit line.
- [[a-baseline-run-replays-the-base-commits-own-failure]]: A CI job that also runs the merge base reports the base's failure as the PR's, so a PR that fixes a broken base still shows red until it merges.
- [[a-build-in-a-hard-linked-tree-writes-into-every-linked-copy]]: Webpack writing js/ in place in a mount whose built files are hard-linked overwrites every other copy sharing those inodes, including other sessions' clones
- [[a-check-that-reads-the-source-cannot-see-the-artifact]]: Nine apps shipped complete translation catalogues no browser ever received; six ran an l10n check that passed throughout because it read the JSON, not the JS the browser loads
- [[a-free-gate-number-can-be-taken-while-your-branch-is-open]]: Gate 104 was free when the branch was cut and claimed by another branch before it merged; the renumber must anchor on the gate name, not the number.
- [[a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction]]: A gate annotation whose category list is CLOSED is telling you to fix the finding, not to opt out — taking it with a category that is not true buys green with a false declaration.
- [[a-gate-message-that-describes-the-wrong-comparison]]: gate-103 says \"byte-for-byte copy\" but compares parsed .js translation VALUES; an md5 sweep over l10n/*.json reported clean over a tree the gate was failing.
- [[a-gate-run-from-the-wrong-cwd-or-a-stripped-tree-answers-confidently-and-wrongly]]: gate-107 reported every app failing, then every app passing, from input shape alone — three false fleet verdicts in one session
- [[a-green-suite-exits-1-without-a-coverage-driver]]: A PHPUnit suite with zero failures returns exit 1 when no xdebug or pcov is installed, so the standing verify-by-exit-code rule reads red on a green suite
- [[a-per-file-psalm-run-cannot-report-a-stale-baseline]]: Psalm's UnusedBaselineEntry only ever appears on a FULL run, never on a per-file one, so verifying a refactor file-by-file reports green and the development push then goes red. Cost openregister PR #3532 a red psalm job on 2026-09-08.
- [[a-red-upstream-of-the-suite-reports-nothing-about-the-suite]]: A red upstream of the suite reports nothing about the suite
- [[a-rename-detonates-every-diff-scoped-gate]]: An app-id rename touches nearly every file, so every DIFF-scoped gate and the coverage ratchet fire at once — dossiq's gate-16 went from a handful to 102 findings and the ratchet failed on 325 untested statements
- [[a-scratch-dir-probe-omits-the-repo-config-that-decides-the-answer]]: I copied package.json+lock into a scratch dir to test installability, never saw the repo's .npmrc (legacy-peer-deps=true), and reported 10 of 21 fleet apps as broken when none were
- [[a-shared-icon-vocabulary-collides-on-english-words]]: gate-60 maps a schema TITLE to an ADR-077 concept, so a word meaning different things in two domains gets the wrong icon. Adopting blindly is as wrong as ignoring; the app's own description settles it.
- [[a-shipped-step-dated-before-its-users-reaches-nobody]]: A walkthrough step marked sinceVersion equal to the existing tour is never shown to anyone who already onboarded — and the gate that demanded it reports PASS.
- [[a-sparse-clone-drops-npmrc-and-npm-resolves-differently]]: A sparse clone of only package.json + lockfile left out .npmrc (legacy-peer-deps=true in 8 fleet repos), so npm ERESOLVEd on peer ranges the repos tolerate; 8 of 18 "lock out of sync" failures were the instrument
- [[a-symlinked-node-modules-turns-a-first-party-sweep-into-a-false-red]]: In a clone whose node_modules is a symlink, rollup emits dependency chunks under an absolute-path mirror inside dist/esm, so a sweep that excludes only the dist/esm/node_modules/ prefix reports ajv and leaflet as first-party offenders.
- [[a-symlinked-vendor-autoloads-the-other-clones-lib]]: A lane clone with vendor symlinked to another clone's vendor runs PHPUnit against the OTHER clone's lib/: composer's autoload_psr4 $baseDir resolves through the symlink (29 Oct 2026, dossiq lanes)
- [[a-symlinked-vendor-dir-tests-the-other-checkout]]: Symlinking vendor/ into a worktree makes PHPUnit load the app's classes from the MAIN checkout, so with-fix and without-fix runs agree and prove nothing.
- [[a-verification-environment-richer-than-production]]: My dev stack had an active organisation and the CI runner did not, so a half-fix that resolved the ACTIVE organisation went green locally and shipped the original defect
- [[a-verification-step-that-only-warns-is-not-a-check]]: I added a step to verify the live site served the new build; it emitted ::warning on a mismatch, so it detected eleven stale sites and let every job go green.
- [[an-optional-walkthrough-step-with-no-anchor-is-skipped]]: CnWalkthrough silently skips an optional step whose target element is absent, so a tour step can ship fleet-wide and reach nobody.
- [[composer-audit-reads-vendor-not-the-lock]]: Plain `composer audit` audits the INSTALLED vendor tree; CI resolves from the lock, so the two disagree and the local one invents CVEs.
- [[composer-check-strict-exits-0-when-its-300s-timeout-cuts-it-short]]: 2026-09-01 — on dossiq, `composer run check:strict` as ONE script hits composer's 300s process timeout and exits 0 with later stages never run; run each stage individually
- [[composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass]]: `composer phpmd` runs all of lib/ in one process and is OOM-killed on this box, so the run that \"passed\" had died; a per-directory sweep found two real violations it hid
- [[controls-that-pass-for-the-wrong-reason]]: Two measured traps where a verification step reported success for a reason unrelated to what it claimed to test — inherited node_modules, and git check-ignore's negation exit code.
- [[diff-check-gates-skip-without-hydra-gates-home]]: diff-check.py reports GREEN with the gates row SKIPPED unless HYDRA_GATES_HOME points at the vendored hydra-gates package (a hydra checkout makes it loop forever); and waiting on a build needs tail --pid inside a Monitor, because the block-polling hook refuses until/sleep loops and echo-waiting heartbeats
- [[diff-scoped-gates-opened-19-of-77]]: My local `--scope-to-diff` gate run passed 19 gates; CI forces a full-repo run of 77 and failed. Same tree, different verdict.
- [[gh-api-prints-the-error-body-to-stdout]]: gh api writes a failed call's JSON error body to STDOUT, so \"non-empty output means found\" fails OPEN; it nearly marked never-pushed commits as merged and deletable
- [[head-on-a-pipeline-sigpipes-the-command-and-reports-zero]]: Piping a long-running check into grep|head kills it early via SIGPIPE and reports head's exit 0, so a truncated run reads as a clean pass.
- [[hydra-gates-run-inside-the-server-tree-crash-their-js-validators]]: The hydra-gates checkout at apps-extra/.github sits under server/package.json with type module, so the gates' CommonJS validators crash ('require is not defined in ES module scope') and gate-53 reports a crash, not a verdict; run gates from a clone outside the server tree with HYDRA_GATES_HOME.
- [[launchpad-null-entity-loader-breaks-simplexml-load-file-in-every-app]]: CORRECTED 2026-10-02 - Nextcloud 34 core itself installs a null libxml entity loader in OC::init(), so simplexml_load_file() fails for every app under a booted NC 34; launchpad only repeats it
- [[my-own-gate-tripped-the-suite-that-catches-gates]]: Gate 97 (written as 96, renumbered after a collision) reported PASS over a scope excluding every planted defect — the .github#374 shape — and I had written and reviewed it as 'deliberately full-tree'; the suite made me prove it instead of asserting it
- [[naming-an-annotation-in-docblock-prose-makes-it-an-annotation]]: Writing \"Declared with @uses\" in a PHPUnit test docblock parsed as an empty @uses and warned once per test method; the whole class of failure is invisible to phpunit --no-coverage.
- [[npm-peer-resolution-traps]]: --legacy-peer-deps UNINSTALLS peers (faking 49 failures), npm reports one ERESOLVE at a time, and two peers with disjoint ranges deadlock instead of chaining
- [[npm-run-and-bare-node-give-different-verdicts]]: The same check script exits 0 via `npm run` and 1 via bare `node`, because npm injects npm_package_* env vars that a probe build reads; the bare run is the one that lies.
- [[occ-config-write-is-invisible-to-web-for-3-seconds]]: Nextcloud 34 AppConfig keeps a 3 s local cache per web worker, so a page loaded right after an occ config write still sees the old value
- [[openregister-test-all-has-13-inherited-audittrail-errors-in-a-bare-clone]]: openregister `composer check:strict` in a bare lane clone (Oct 2026) exits 1 on 13 AuditTrail* test errors 'OC\\DB\\Schema\\Table is not loadable'; they are harness errors that pass with the Nextcloud bootstrap, so compare against development before calling a PR red
- [[overriding-home-for-cache-isolation-breaks-the-composer-wrapper]]: Setting HOME to a lane dir to isolate ~/.pdepend breaks every nested `composer` call (the wrapper runs $HOME/.local/share/composer.phar), so check:strict "fails" without running any check
- [[payouts-test-testwithdrawandraiseagain-is-a-microtime-flake-not-a-regression]]: dossiq PayoutServiceTest::testWithdrawAndRaiseAgain fails intermittently in check:strict because PayoutService::buildReference hashes (string) microtime(true), which keeps 4 decimals, so two calls inside 100 microseconds collide.
- [[pdepends-cache-reports-a-complexity-you-already-fixed]]: PDepend caches parsed ASTs in ~/.pdepend, so phpmd keeps reporting a complexity finding after the method is split; scanning a subdir and its parent then disagree about the same file.
- [[php-on-the-composer-wrapper-prints-it-and-exits-0]]: `php -d memory_limit=2G $(command -v composer) check:strict` runs nothing: `composer` on this box is a bash wrapper, php prints it as text and exits 0, so a strict run reads green in under a second.
- [[phpunit-discards-coverage-for-a-test-that-touches-an-unlisted-class]]: Under beStrictAboutCoverageMetadata PHPUnit marks a test risky AND throws away its coverage, so a coverage guard reads a huge drop while every test stays green
- [[phpunit-goes-red-on-risky-only-when-coverage-runs]]: Adding a collaborator to a constructor turned 6 PHPUnit matrix cells red with ZERO test failures; the strict-coverage RISKY check only fires when a coverage driver is collecting, so a plain local phpunit run cannot reproduce it.
- [[portaliq-local-checks-and-inherited-reds]]: portaliq local verification traps (Oct 2026): check:specs is an && chain, check:site-edit-mode needs a production build, composer refuses a global plugin with vendor outside the clone, and 46 'Class OC not found' PHPUnit errors are inherited
- [[read-the-exit-code-not-the-summary-line]]: eslint printed \"0 errors\" and exited 2, phpunit printed \"OK\" and exited 1; three CI failures were reported as green because the summary line was read instead of $?
- [[shared-analyser-caches-lie-under-parallel-lanes]]: 2026-09-14: six concurrent composer check:strict runs on one host poisoned each other through /tmp/phpstan (result cache) and ~/.pdepend (phpmd AST cache): 1000+ phantom phpstan errors in untouched files, phpmd reporting a pre-refactor complexity for three runs; cold-cache phpmd on openregister shows 1,110 unbaselined findings
- [[the-config-you-raised-is-not-the-one-ci-reads]]: An app can ship two playwright configs on purpose; the shared workflow prefers tests/e2e/playwright.config.ts, so raising a limit in the root one changes nothing
- [[the-coverage-guard-flags-deleting-well-tested-code]]: A change that DELETES well-covered methods from a surviving file fails the coverage guard even though no surviving line lost coverage; deletion-neutral only neutralises whole files.
- [[the-coverage-guard-judges-changed-files-against-a-100-percent-base]]: dossiq's Guard coverage baseline step measures the code a PR KEEPS or ADDS in the files it touches, against those same files' base coverage. When the base is 100% (28/28 statements), every untested line in the new code fails the build: 83.52% then 93.58% then 96.37% then 99.72% all read FAIL. Download the run's coverage-report artifact and read clover.xml for the uncovered line numbers instead of guessing; three CI rounds were lost guessing
- [[the-gate-runner-judges-nothing-without-a-delta-base]]: Running run-hydra-gates.sh locally without BASE_REF makes every diff-scoped gate report NOT APPLICABLE — which reads like green but measured nothing.
- [[the-obvious-fix-for-one-gate-breaks-a-passing-one]]: Two CI gates can be in tension, so a checker's own suggested remedy swaps one red gate for another
- [[the-wrong-phpunit-bootstrap-manufactures-failures]]: Running phpunit with --bootstrap overriding the one phpunit.xml declares invented ~109 failures that looked like regressions
- [[thematiq-check-strict-skips-the-unit-suite-outside-a-server-tree]]: In a thematiq clone outside a Nextcloud server tree, `composer check:strict` SKIPS test:all (needs ../../lib/base.php), so its result says nothing about the tests; `phpunit -c phpunit-unit.xml --no-coverage` runs the whole unit suite (~2900 tests, 3 min) in a bare clone.
- [[this-repo-has-two-playwright-configs-and-ci-reads-the-other-one]]: decidiq ships both playwright.config.ts and tests/e2e/playwright.config.ts; raising globalTimeout in the root one did nothing because CI resolves the test-path one first
- [[three-verifier-traps-that-fail-for-reasons-that-are-not-the-code]]: composer check:strict exits 1 on composer's own 300s timeout, hydra-gates picks origin/HEAD=main as its base, and a drift test compares against a stale sibling checkout — three red verdicts that are not about your code
- [[two-runs-writing-one-result-file-mix-their-verdicts]]: Restarting a check that writes per-step exit codes to a fixed rc file, while the previous run was still in its later steps, produced one file holding both runs' lines; it read as a verdict for a tree neither run tested.
- [[verifying-a-linter-by-its-tail-reads-the-last-two-files]]: I confirmed "phpcs clean" from `| tail -20` of a full-tree run; the tail is the last two files, not the verdict, and one real error sat 600 lines up.
- [[vitest-exits-1-with-every-test-green-on-an-unhandled-rejection]]: vitest reported 1364/1364 and 1732/1732 passed yet exited 1, because one unhandled rejection or error outside a test fails the run; the cause was a load-timed-out worker handshake in an untouched spec.
- [[xdebug-alpha-made-phpunit-time-out-fleet-wide]]: From 2026-09-10 every openregister PHPUnit leg hit the 45-min cap: setup-php began installing Xdebug 3.6.0alpha1 (unpinned `coverage: xdebug`), ~12x slower, fleet-wide

<!-- MEMBERS:END -->
