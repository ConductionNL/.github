---
name: memorymd-compaction-2026-08-27
description: Verbatim MEMORY.md bullets as they stood before the 2026-08-27 compaction, including every 🔑 sub-hint trimmed from the index
metadata:
  type: reference
  node_type: memory
  hub: hub_history
  visibility: public
---

MEMORY.md hit 23,954 bytes against a 24.4KB read limit, so it was compacted on
2026-08-27 by trimming the 🔑 sub-hints from each index line. Every link was
kept. The full pre-compaction text follows verbatim — if an index line now
reads thinner than you need, the hint you are missing is here (and, for most,
in the linked reference file itself).

# Project Memory

Index ONLY — one line per file; **open the linked file, the detail lives there.** ⚠️**Has repeatedly grown past its load limit, silently dropping its own tail.** Keep entries ~200 chars; when over, MERGE sibling entries rather than delete a link.

## Non-negotiables (always apply)
- 🔴🔥**`git add <file>` THEN `git commit` COMMITS THE WHOLE INDEX** — swept 19 of another session's staged renames into my commit → [index-trap](reference_git-commit-takes-the-whole-index-not-your-paths.md). Use `git commit -- <paths>`.
- 🔴 **GEEN CODEBERG — GitHub is de enige host, ook voor issues** ([feedback](feedback_github-primary-codeberg-mirror.md)) · **NO `Co-Authored-By`** · **NO sed/awk/script edits to code** · **always `--base development`** · **cap agents at 4** · **never `rm -rf` the dir your shell is in** · full guardrails → [hub_git-safety.md](hub_git-safety.md)
- 🔴🔥**OTHER SESSIONS WORK THE SAME BACKLOG — SEARCH FOR AN EXISTING FIX BEFORE BUILDING ONE** (3 collisions in one session; 2 already merged) → [parallel-fix](reference_check-for-a-parallel-fix-before-building-one.md). 🔑`git log origin/development -5 -- <file>` · 🔑salvage the DELTA, their fix usually misses the straggler outside the obvious cluster.
- 🔴 **READ BEFORE ANY GIT ACTION** → [hub_git-safety.md](hub_git-safety.md): quiet-push trap, parallel-session checks, worktree closeout, branch/merge authority, release verification.

## The meta-lesson: instruments that lie
- 🔴🔥**"PRE-EXISTING" IS A STATEMENT ABOUT *WHEN*, NOT ABOUT *WHETHER*** — I dismissed 11 red e2e specs 3× (even control-proving they predated me); every one correctly named a broken v-model → [red-suite-dismissed](reference_a-long-red-suite-trains-you-to-dismiss-real-defects.md). 🔑read the test NAME before the diff · 🔑a permanently-red gate is worse than none.
- 🔴🔥**AN INSTRUMENT THAT RAN AND REPORTED IS NOT EVIDENCE — ask what it would have said if the thing were BROKEN** → [instrument-if-broken](reference_would-the-instrument-say-the-same-thing-if-it-were-broken.md). Five in one session.
- 🔴🔥**FOUR INSTRUMENTS REPORTED SUCCESS OVER A REAL FAILURE IN ONE SESSION** → [instrument-lies](reference_the-instrument-reported-success-four-times.md). ⚠️`if: failure()` does NOT fire on a CANCELLED job.
- 🔴🔥**A CHECK THAT DETECTS THE FAILURE AND THEN PASSES IS NOT A CHECK** — my verifier `::warning`ed over 11 stale docs sites → [warn-not-check](reference_a-verification-step-that-only-warns-is-not-a-check.md).
- 🔴🔥**A CHECK THAT READS THE SOURCE CANNOT SEE THE ARTEFACT THE RUNTIME LOADS** — 9 apps shipped 8,137 translations no browser received → [source-vs-artifact](reference_a-check-that-reads-the-source-cannot-see-the-artifact.md). ✅ closed 2026-08-24.
- 🔴🔥**`gh api --jq` ON A 404 PRINTS `null`, WHICH SHELL `-n` READS AS PRESENT** — reported 15 non-existent branches as existing → [jq-null-truthy](reference_jq-null-is-truthy-in-shell.md). Compare a COUNT, never test emptiness.
- 🔴🔥**A CANCELLED CHECK IS NOT A FAILED CHECK** → [cancelled-not-failed](reference_a-cancelled-check-is-not-a-failed-check.md). Read the LATEST entry per check NAME (`total` > `distinct` = two runs attached). 🔴🔥**AN AGGREGATOR WHOSE DEPS ARE CANCELLED REPORTS *FAILURE*** — a concurrency group keyed on the branch alone made a release PR cancel its own release run → [release-self-cancel](reference_a-release-pr-cancelled-its-own-release-run.md). 🔑the tell is the SIBLING jobs · 🔑a prerelease branch needs `main` merged back or it publishes BELOW stable.
- 🔴🔥**A CONFLICTING PR RUNS NO CI AT ALL — 4 green checks looked exactly like 41** → [conflicted-pr-ci](reference_a-conflicted-pr-silently-gets-no-ci.md). The tell is the check COUNT, not the colour.
- 🔴🔥**I READ `main` WHEN THE FLEET WORKS ON `development`** — the Contents API defaults to the DEFAULT branch → [first-commit-green](reference_a-pr-green-describes-only-its-first-commit.md). Always pass `?ref=`.
- ⚠️**`gh run list --branch X` ALSO RETURNS `pull_request` RUNS whose head is X** — a PR-event failure is NOT the branch's state. Use `--event push`. (Misread planninq as red on 2026-08-25; the push run on the same SHA was green.)
- 🔴🔥**I PUBLISHED THREE WRONG CAUSES IN ONE SESSION, EACH MEASURING A REAL ARTIFACT ABOUT A DIFFERENT WORLD** → [wrong-version](reference_i-measured-the-wrong-version-three-times.md). Pin the version the FAILING environment resolves.
- 🔴🔥**MY OWN GATE TRIPPED THE SUITE THAT CATCHES GATES** → [gate-tripped-me](reference_my-own-gate-tripped-the-suite-that-catches-gates.md). 🔑allowlisting needs a MEASUREMENT of what it computed · 🔑`run-helper-suites.sh` **exits 0 with `failed: 2`.**
- 🔴🔥**FIXING AN OVERLAY SO IT FINALLY *OPENS* BREAKS EVERY E2E THAT CLICKS BEHIND IT** — a wizard that could never open broke `navigation.spec.ts` the day it could → [first-run-overlay](reference_a-first-run-overlay-breaks-every-e2e-that-clicks-behind-it.md). 🔑the failure names an ELEMENT, not the overlay · 🔑seed the dismissal in `globalSetup`'s storageState, over a RANGE of versions · 🔑**a throttled login reports as WRONG CREDENTIALS** → [bruteforce](reference_bruteforce-disable-flag-is-not-a-kill-switch.md).
- 🔴**AN E2E RUN OVER A TREE YOU ARE EDITING DESCRIBES NO COMMIT** — a half-applied edit read as a real regression → [e2e-vs-edits](reference_an-e2e-run-over-a-tree-you-are-editing-describes-no-commit.md). 🔑**opcache: `apachectl -k graceful` before measuring.**
- 🔴**A MERGE SWEEP CAN OUTRUN ITS OWN CI** — 8 apps stuck 1-6 commits behind their green E2E; identical numbers 20min apart was a TREADMILL, not a stall → [sweep-outruns-ci](reference_a-merge-sweep-can-outrun-its-own-ci.md). 🔑approving 142 held runs built a 167-deep queue · 🔑stop merging, drain, THEN measure.
- 🔴🔥**A LOOP THAT `continue`s ON ERROR REPORTS A BLACKOUT AS UNANIMOUS SUCCESS** — my monitor queried a workflow name that does not exist, measured **0 of 21** apps and announced ALL GREEN → [blackout-as-success](reference_a-loop-that-continues-on-error-reports-a-blackout-as-success.md). 🔑print the COUNT you measured · 🔑E2E is a JOB inside Code Quality, not a workflow.
- 🔴🔥**`--legacy-peer-deps` UNINSTALLS PEERS, so it invalidates any A/B** — 49 fake failures I nearly blamed on gridstack → [npm-peers](reference_npm-peer-resolution-traps.md). 🔑use `--force` · 🔑npm reports ONE ERESOLVE at a time · 🔑disjoint peers DEADLOCK (babel 8) · 🔑run `development` as a CONTROL: 4 apps could not `npm install` at all.
- [hub_ci-lies.md](hub_ci-lies.md) · [ci-instruments-that-lie.md](ci-instruments-that-lie.md) — the full CI catalogue.

## Silent no-ops and hollow green
- 🔴🔥**THE NC APP STORE HAS NO VERSION-ORDERING RULE — a LOWER version uploads with HTTP 200 and is then never offered to anyone** → [appstore-downgrade](reference_the-app-store-accepts-a-downgrade-with-a-200.md). 🔑read `/api/v1/apps.json` (NOT the per-platform one, it DROPS releases) · 🔑renaming `<id>` = a NEW store entry AND needs a new Nextcloud cert (`CN = id`) · 🔑18 of 21 apps recorded GREEN releases publishing nothing.
- 🔴🔥**A CLASS THAT EXISTS IS NOT A CLASS THAT RUNS** — `ImportFlowRegister` was fully written and named ZERO times in `info.xml`, so the `flows` register never existed → [class-vs-registration](reference_a-class-that-exists-is-not-a-class-that-runs.md). 🔑`grep -c <Class> info.xml` · 🔑ADR-005 Rule 1 checks the half that complied · 🔑**the outlier in a clean correlation IS the diagnosis.**
- 🔴🔥**OR's `_limit` MEANT THREE DIFFERENT THINGS on three read paths — `0` = no rows / one row / 200 rows, and `abc` became `LIMIT 0`** → [or-limit](reference_openregister-limit-meant-three-different-things.md). ✅ fixed #2885; absent `_limit` was UNBOUNDED on the canonical path.
- 📦 **9 older silent-no-op entries moved to [patterns.md](patterns.md)** (compacted 2026-08-26): job-rename orphans `oc_jobs`, path-keyed config, stale `statusCheckRollup`, unmatched Vue slot, e2e stand-downs, applies-not-reports, catch-hides-bug, unsettable guard, `runAsSystem()`.
- 🔴🔥**A VALIDATOR AND AN EXECUTOR EACH OWNING A COPY OF THE GRAMMAR DRIFT SILENTLY** — 24 filters accepted at save, matched nothing at run → [grammar-drift](reference_the-accepted-grammar-must-be-the-executable-one.md).
- 🔴🔥**A REUSABLE WORKFLOW GETS NO SECRETS BY DEFAULT, AND MAPPING FROM A NON-EXISTENT SECRET YIELDS "" SILENTLY** → [reusable-secrets](reference_a-reusable-workflow-gets-no-secrets.md). Real names: `CF_API_TOKEN`/`CF_ACCOUNT_ID`.
- 🔴🔥**A BARE CONTROL PARAM IS APPLIED AS A PROPERTY FILTER — `?limit=200` returns 0 rows with HTTP 200** → [bare-control-param](reference_a-bare-control-param-is-a-property-filter.md). OR control params need `_` prefix.
- 🔴🔥**A CLIENT-SIDE FILTER OVER SERVER-PAGED DATA SILENTLY DROPS ROWS** → [paged-filter](reference_client-side-filter-over-server-paged-data.md). A failing UI assertion can be a lie told by the fixture.
- 🔴**ARCHIVING A CHANGE BREAKS EVERY `@spec` TAG POINTING AT IT** — ~300 dead tags, no gate dereferences them → [dead-spec-tags](reference_archiving-a-change-breaks-every-spec-tag-pointing-at-it.md).

- 🔴🔥**CLOSING AN ISSUE IS NOT CLOSING A DEFECT CLASS** — fixed ONE; the same placeholder sat in 54 more → [defect-class](reference_fixing-one-instance-of-a-defect-class.md). 🔑a CHECK's number beats a derived one · 🔴a 14-space `replace_all` is a SUBSTRING of a 16-space line · 🔴🔥**half-translating gave a PLAUSIBLE WRONG NUMBER** · 🔑ask who READS it: 196 of 263 aggregations have no reader · 🔴🔥**A DOCBLOCK THAT NAMES AN ANNOTATION RE-DECLARES IT** — my comment about removing `@covers` was parsed as `@covers` and failed 6 CI cells; I then wrote the same literal into the comment explaining the trap · 🔑**build the missing capability, never widen the grammar** — a second string-shaped grammar is what created the mess.
- 🔴🔥**A SCOPING FILTER THAT STOPS AT THE JOIN IS A CROSS-TENANT READ** — another tenant's budget shown as a plausible number → [join-scoping](reference_a-scoping-filter-that-stops-at-the-join.md). 🔑naming "three controls" made the fourth invisible.
- 🔴🔥**FOUR LAYERS AGREED ON A SHAPE NONE OF THEM PRODUCED** → [four-layers](reference_four-layers-agreed-on-a-shape-none-of-them-produced.md). 🔑**a filter on a NON-EXISTENT property returns 0 rows, HTTP 200** · 🔑an unknown `@placeholder` stays LITERAL · 🔑only a live instance found it.

## Tests and fakes that cannot fail
- 🔴🔥**TWO CHECKS OVER ONE GENERATED ARTEFACT CAN BE MUTUALLY UNSATISFIABLE** — l10n `.js` must mirror `.json` AND hold only reachable keys; a STALE artefact hid the conflict, regenerating surfaced 113 → [two-checks](reference_two-checks-over-one-artefact-can-be-mutually-unsatisfiable.md). 🔑a key reached by a DYNAMIC `t()` looks unused · 🔑re-measure an inherited red before fixing it.
- 🔴🔥**THREE RUNS OVER IDENTICAL CODE GAVE THREE ANSWERS — a leaked grant decided the refusal BASELINE** → [inherited-state](reference_a-test-that-inherits-state-instead-of-establishing-it.md). 🔑a dead fixture uid wore the guard's OWN refusal sentence · 🔑`catch{return null}` turned the LOGIN PAGE into "no second account", 11 skips, `0 failed` · 🔑**run it TWICE before believing either result.**
- 🔴🔥**A SKIP CANNOT TELL "NEVER SEEDED" FROM "THE SEEDER SHOULD HAVE MADE THIS AND DIDN'T" — and reports the second as a PASS** → [skip-absent-vs-broken](reference_a-skip-cannot-tell-absent-from-broken.md). 🔑**a TOTAL is not a verdict: "436 passed, 0 failed" still hid a skipped spec.**
- 🔴🔥**I DISPROVED A CORRECT HYPOTHESIS USING TESTS THAT COULD NOT FAIL AS A CONTROL GROUP** — 43 `#/…` navigations on a history router all rendered the DASHBOARD → [hash-in-history-spa](reference_a-hash-url-in-a-history-mode-spa-lands-on-the-index.md). 🔑**ask what a passing test ASSERTS before counting it** · 🔑fetch CI's playwright-report artifact.
- 🔴🔥**AN ASSERTION INSIDE A *CLOSED* SIDEBAR CAN NEVER PASS** — one test was the ONLY red across 6 pipelinq PRs and burned 3 plausible fixes → [closed-container](reference_an-assertion-on-a-closed-container-can-never-pass.md). 🔑read the failure's `error-context.md` a11y tree · 🔑**seed first** — unseeded, I measured the SETUP WIZARD.
- 🔴🔥**`expect(await locator.count())` CANNOT RETRY — it measures the pre-fetch DOM** → [count-snapshot](reference_a-count-snapshot-is-not-a-retrying-assertion.md). 🔑fails-once-passes-on-retry = TIMING, not a missing feature · 🔑a wait on a container BOTH pages satisfy returns instantly.
- 🔴🔥**A MOCKED RESULT SET VALIDATES YOUR FIXTURE, NOT YOUR SQL** — queried `id` on a shard table whose PK is `_id`; 18 green tests → [mock-vs-sql](reference_a-mock-validates-your-fixture-not-your-sql.md). OR shard tables underscore control columns.
- 🔴🔥**A FAKE VALIDATES THE QUERY YOU WROTE** — an OR seed slug lives in `@self` METADATA, not as a field → [fake-validates-query](reference_a-fake-validates-the-query-you-wrote.md).
- 🔑**THE CI COVERAGE RATCHET IS REPRODUCIBLE LOCALLY** — pcov in a throwaway `php:8.3-cli` container gave CI's exact figures (336/397, 330/383) → [coverage-ratchet](reference_reproduce-the-coverage-ratchet-locally.md). 🔑a PHPUnit cell can fail with **every test green** · 🔑`COMPOSER_PROCESS_TIMEOUT=0` — check:strict times out at 300s and calls it a failure.
- 🔴🔥**A STUB'S PARAMETER *NAMES* ARE THE CONTRACT WHEN CALLERS USE NAMED ARGS** — 18 tests green locally, **all 6 PHPUnit cells + psalm red** in CI → [stub-param-names](reference_a-stubs-parameter-names-are-a-contract.md). 🔑the CI error names the STUB's fiction, not the caller · 🔑psalm never sees the sibling app: add `<referencedClass>`.
- 🔴🔥**ONE TOOL GREEN IS NOT THE MIGRATION VERIFIED** — PHPUnit green, psalm/phpstan red on 3 apps → [one-tool-green](reference_one-tool-green-is-not-the-migration-verified.md).
- 🔴🔥**MOVING A CLASS INTO A NAMESPACE THE SOURCE APP STUBS MAKES ITS TESTS VALIDATE A FAKE, GREENLY** → [stub-swallows-the-move](reference_moving-a-class-out-of-an-app-that-stubs-its-new-namespace.md). 🔑same-namespace refs need no `use` · 🔑conserve test AND assertion counts.

## Blast radius and references
- 🔴🔥**A SUBMODULE WITH NO `.git` FILE ANSWERS AS ITS PARENT** — opencatalogi reported the SUPERPROJECT's remote/branch/5,642 dirty files, and 67 tracked files were missing → [no-git-file](reference_a-submodule-with-no-git-file-answers-as-its-parent.md). 🔑`ls -d <dir>/.git` · 🔑`git diff A..B` on a stale branch reads as mass deletion; use `A...B`.
- 🔴🔥**A PERMISSIVE CARET PROVES NOTHING — `package-lock.json` decides what installs.** buildiq ranged `^2.6.2` (permits 2.19.0) while the LOCK pinned 2.11.1, so a new prop would have been an inert attribute → [ncvue-release](reference_merging-nextcloud-vue-to-development-does-not-release-it.md). Also: nc-vue publishes only from `main`/`beta`.
- 🔴🔥**A SINGLE-WORD TITLE HIDES A SLUG MISMATCH** — OR slugifies: `Course`→`course` resolves, `DossierNote`→`dossiernote` 404s; **case-insensitive does NOT insert hyphens** (`GroupPlanSubgroup` ≠ `group-plan-subgroup`, and the list answered 200 with 0 rows) → [slug-mismatch](reference_a-single-word-title-hides-a-slug-mismatch.md). 🔑a 404/empty LIST is a resolution failure, never absence.
- 🔴🔥**A QUERY OVER STORED ROWS CANNOT SEE A GENERATOR** → [rows-vs-generators](reference_a-query-over-stored-rows-cannot-see-a-generator.md). Count GENERATORS, not records.
- 🔴🔥**APP-ID RENAME — READ ALL FIVE FIRST.** A cross-app id is a RUNTIME lookup, so a rename silently no-ops the integration → [cross-app-id](reference_a-cross-app-id-reference-is-a-runtime-lookup.md) (fix = a LIST) · `development` finished it, `beta`/`main` did NOT → [dev-vs-beta-ids](reference_development-and-beta-disagree-on-every-app-id.md) · ~11 channels a grep never reaches → [channel-inventory](reference_the-app-id-channel-inventory.md) · orphans per-user preferences → [appid-preferences](reference_an-app-id-rename-orphans-per-user-preferences.md) · `x-openregister.app` moves with the register SLUG → [or-app-attribution](reference_x-openregister-app-is-load-bearing.md).
- 🔴🔥**A CSS CLASS IS A PUBLIC CONTRACT** — a rename broke 3 apps' E2E → [class-rename](reference_a-css-class-rename-in-a-shared-lib-breaks-consumers-silently.md).
- 🔴🔥**A URL `{placeholder}` IS THE BINDING KEY** — nine dossiq endpoints answered 400 for every request → [placeholder-binding](reference_a-url-placeholder-name-is-a-binding-key.md).
- 🔴🔥**A DECLARED SCHEMA WITH NO WRITER IS NOT A MIGRATION TARGET** → [no-engine](reference_a-schema-without-an-engine-is-not-a-migration-target.md). Measure the target's WRITE path.
- 🔴🔥**A "CANONICAL" REFACTOR IS A BEHAVIOUR CHANGE** — `Bootstrap::register()` also registers SERVICES → [apphost-bootstrap](reference_apphost-one-call-bootstrap-clobbers-leaf-services.md). The fix belonged in the gate.
- 🔴🔥**A SHARED SERVICE'S LEFTOVER CONTEXT HIJACKED THE NEXT CALLER** → [service-context-leak](reference_shared-service-context-leaks-between-callers.md). Isolation must be symmetric.
- 🔴🔥**THE STRING A USER READS IS NOT THE VALUE THE SYSTEM STORES** — translating enum labels killed every badge colour → [display-vs-stored](reference_display-string-is-not-the-stored-value.md). A squash-merge makes merged commits look unmerged — verify by CONTENT.
- 🔴🔥**A WORKING REMOTE URL IS NOT THE CURRENT REPO NAME** — GitHub redirects a rename → [remote-not-name](reference_a-working-remote-url-is-not-the-current-repo-name.md). Never map a slug across hosts.

## Gates and process
- 🔴🔥**A GATE ESCAPE HATCH WITH A CLOSED CATEGORY LIST IS A FIX INSTRUCTION, NOT AN OPT-OUT** → [closed-vocabulary](reference_a-gate-escape-hatch-with-a-closed-vocabulary-is-a-fix-instruction.md). False-category green is worse than red.
- 🔴🔥**A RENAME DETONATES EVERY DIFF-SCOPED GATE AT ONCE** — dossiq gate-16 went to 102 findings → [rename-gates](reference_a-rename-detonates-every-diff-scoped-gate.md).
- 🔴🔥**A NEWLY SHIPPED FULL-TREE GATE REDDENS EVERY BRANCH CUT BEFORE THE FIX** → [new-full-tree-gate](reference_a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix.md). 🔑the tell is the GATE COUNT · 🔑fetch the REAL gate from ConductionNL/.github. **BUT `update-branch` is only ONE of three cases** → [stale-dev-green](reference_a-green-development-may-simply-not-have-run.md): base==dev-head + dev "green" = dev simply has NOT RUN since the gate shipped; "already up-to-date" is the tell and the debt is REAL.
- 🔴🔥**A BOT BACKLOG THAT ONLY GROWS MEANS MERGING IS IMPOSSIBLE, NOT THAT NOBODY BOTHERED.** `[skip ci]` suppressed the ONE REQUIRED check so auto-merge never fired → [release-loop](reference_the-release-loop-opens-prs-nobody-merges.md) (✅#578; **GREEN + BLOCKED = a check that never RAN**; merging blindly DOWNGRADES) · dependabot with no `target-branch` aims at the DEFAULT branch, which protection refuses → [bot-pr-protected-branch](reference_a-bot-pr-aimed-at-a-protected-branch-can-never-merge.md) (🔑check `.default_branch`, not the config).
- 🔴🔥**DELETING AN npm `overrides` ENTRY DOES NOT UNDO IT — restore the LOCK** → [override-lock](reference_removing-an-npm-override-does-not-downgrade-the-lock.md). 🔑`npm audit` was happy with two trees whose BUILD was dead; run a control build first.
- 🔴🔥**A PATCH THAT ONLY APPLIES WITH FUZZ IS ALREADY BROKEN** — composer-patches 2.x drops fuzzy `patch`; drift = ALL 11 CHECKS RED → [fuzzy-patch](reference_a-fuzzy-patch-hides-drift-until-the-patcher-gets-strict.md). 🔑a fuzzy re-apply wrote code that did not PARSE and `grep -c` called it success.
- 🔴🔥**A `.gitignore` SUBSTRING GLOB SWALLOWED A CLASS info.xml REGISTERS** → [gitignore-glob](reference_a-gitignore-substring-glob-swallows-real-source-files.md). `git add` skips an ignored file WITHOUT A WORD.
- 🔴🔥**THE ACTIONS MINUTES METER COUNTS PRIVATE REPOS ONLY — public fleet minutes are $0** → [public-minutes-free](reference_public-repo-actions-minutes-are-free.md). ⚠️**hydra CI DISABLED 2026-08-24 → RE-ENABLE 2026-09-01.**
- 🔴**OR's `TriggerScheduleNode` REQUIRES an explicit `runAs`** (owner is not a fallback) — hit integriq and buildiq at once. The request shape did not change; the node's contract did.

## Environment and ops
- 🔴🔥**A RESET BROUGHT THE FLEET UP INACTIVE — 5 SILENT DEFECTS**: a stale ghcr token denies a **PUBLIC** image; a MISSING bind source is auto-created by `up` then BRICKS the container on `restart`; an enable-list of DIR names skips silently; `occ app:enable` says OK for an app with no vendor/ or a pre-rename JS bundle → [dev-env-startup](reference_dev-env-startup-traps.md).
- 🔴 **Disk, ops and workspace hazards moved to [dev-environment.md](dev-environment.md)** (2026-08-27): /tmp scratchpad wiped on restart, scratch farms hold unpushed commits, WSL vs Docker disks, a 37GB log from one app's fatal, `docker system df` measures the VM, submodule-worktree and snap-`gh` traps. Their own files are unchanged.
## Programmes and projects
- [project_fleet-iq-renaming.md](project_fleet-iq-renaming.md) — 🚧 the iq rename rollout; **Planninq** (NOT Planiq — Anaplan PlanIQ™).
- [reference_forms-are-process-steps-programme.md](reference_forms-are-process-steps-programme.md) — 🚧 hrmq: auto-forms render the DATA MODEL, not the process step.
- [project_fleet-pr-backlog-2026-08-24.md](project_fleet-pr-backlog-2026-08-24.md) — the 2026-08-24 sweep: 305 → 91 open PRs.
- ✅ **CLOSED, detail in their files:** jira (🔴83 checks compared the dump to ITSELF → [self-validated-backup](reference_a-backup-validated-against-itself.md)) · [human-workflows](project_human-workflows-on-or-flow.md) (ADR-081 = Vue 3; ADR-065's Vue 2.7 is STALE) · [flow-native-sync](project_flow-native-sync-open-work.md) (🔑a LOOKUP FAILURE ≠ a JUDGEMENT) · [local-llm](project_local-llm-ollama-hermes.md) (an agent blind to its cwd FABRICATED a file).
- [project_shillinq-compliance-programme.md](project_shillinq-compliance-programme.md) — 🚧 compliance + begroting.
- [project_fleet-gate-drift-routine.md](project_fleet-gate-drift-routine.md) — 🔴 BLOCKED: the Friday routine has NEVER run. .github#523.
- [project_opencatalogi-federation-rotterdam-portal.md](project_opencatalogi-federation-rotterdam-portal.md) — federation + Rotterdam portal; no `publicationDate` ⇒ invisible.
- [hub_programmes.md](hub_programmes.md) — completed programmes and their lessons.

## Hubs and long-standing files
- [hub_build-deps-e2e.md](hub_build-deps-e2e.md) — build/boot, npm/registry, E2E state discipline.
- [hub_platform.md](hub_platform.md) — OpenRegister / nextcloud-vue / hydra gotchas.
- [working-style.md](working-style.md) — Ruben's standing feedback and how to work.
- [patterns.md](patterns.md) — the full pattern index (meta-lessons).
- [evergreen-refs.md](evergreen-refs.md) — durable technical reference detail.
- [or-gotchas.md](or-gotchas.md) — OpenRegister platform gotchas.
- [ops-incidents.md](ops-incidents.md) — ops incident log.
- [quality-tooling.md](quality-tooling.md) — quality tooling notes.
- [archive_memorymd-compaction-2026-08-21.md](archive_memorymd-compaction-2026-08-21.md) — verbatim pre-compaction bullets (2026-08-21).
