---
name: memorymd-compaction-2026-09-08
description: What the MEMORY.md index said before the 2026-09-08 compaction that turned it from a 25 KB list into a 13 KB router. Every link survived, in the hub named per section.
metadata:
  type: reference
  node_type: memory
  hub: hub_history
  visibility: public
---

# MEMORY.md detail trimmed 2026-09-08

The index reached 25,161 bytes against a ~24 KB budget, so it was one entry from
silently dropping its tail. It was rewritten as a pure ROUTER: each section keeps
its three to six most load-bearing lines plus a hub pointer, and a canary comment
(`<!-- MEMORY-END -->`) now sits on the last line so a future truncation is visible
rather than silent.

45 entries moved out. Each one was appended verbatim to its section's hub
(listed below), so nothing is reachable only from here. This file is the record of
what the index itself used to say.


### Non-negotiables (always apply) (now in hub_git-safety.md)

- 🔴🔥**MERGING A RELEASE-BUMP PR OPENS THE NEXT ONE**: "no open PRs" is unreachable → [bump-treadmill](reference_merging-a-release-bump-pr-opens-another-one.md). 🔑`\($r)` in a jq string is a SHELL var: the sweep returned EMPTY, not "none".
- 🔴🔥**`.git/modules/openconnector` HOLDS A WORKING TREE** → [oc-gitdir](reference_the-openconnector-submodule-git-dir-holds-a-working-tree.md). 🔑test `rev-parse --git-dir`, NOT `--show-toplevel`; clone instead.
- 🔴🔥**`read-tree`+`commit-tree` WITH A MOVING REF REVERTED A PR**: untouched files merged as DELETIONS → [stale-read-tree](reference_read-tree-with-a-stale-ref-silently-reverts-every-untouched-file.md). 🔑pin the SHA ONCE.
- 🔴🔥**A WORKTREE CAN CHECK OUT NOTHING AND SAY NOTHING**: commits record every other file as DELETED → [empty-worktree](reference_a-worktree-that-never-checked-out-commits-deletions.md).
- 🔴🔥**A PARALLEL SESSION ORPHANED MY PUSHED COMMIT** → [orphaned-commit](reference_a-parallel-session-orphaned-my-commit-in-a-shared-checkout.md). 🔑`git push origin <sha>:refs/heads/<b>`.
- 🔴🔥**AN UNRELATED `git checkout` MID-TASK PUT AN HOUR OF WORK ON `development`** → [no-branch-switch](feedback_no-branch-switch.md). 🔑print `--show-current` IN the commit command.

### The meta-lesson: instruments that lie (now in hub_ci-lies.md)

- 🔴🔥**`composer phpmd` IS OOM-KILLED ON ALL OF `lib/` AND CALLS IT A PASS** → [phpmd-oom-pass](reference_composer-phpmd-is-oom-killed-so-its-pass-is-not-a-pass.md). 🔑sweep per dir; never echo a summary the loop cannot justify.
- 🔴**A PR REBASED MINUTES AGO IS NOT A PR THAT FAILED**: `gh pr checks` still answers PRE-rebase, so my sweep re-rebased 5 PRs on 3 passes and never converged → [rebase-thrash](reference_judging-a-pr-mid-rebase-causes-rebase-thrash.md). 🔑gate on `updatedAt` (<30min = settling); wait long, judge ONCE.
- 🔴**`mergeable` IS `UNKNOWN` ON THE FIRST READ** (GitHub computes it lazily): a one-shot read skipped 76 of 88 PRs; polling merged 53 → [mergeable-lazy](reference_github-computes-mergeability-lazily.md). 🔑a batch conflicts its own siblings; `@dependabot rebase` also clears a red that is just a stale base.
- 🔴🔥**A `CONFLICTING` PR RUNS ZERO WORKFLOWS AND STILL SHOWS 4 GREEN CHECKS** (of 49) → [conflicting-no-ci](reference_a-conflicting-pr-runs-no-workflows-and-still-shows-green-checks.md). 🔑COUNT the checks.
- 🔴🔥**`eslint --fix` HOISTED IMPORTS ABOVE THE SPDX HEADER**, 78 gates still PASSED → [fix-hoists-header](reference_eslint-fix-hoists-imports-above-the-spdx-header.md). 🔑`head -3` after any `--fix`.
- 🔴🔥**`npm run <s>` EXITS 0 WHERE BARE `node <s>` EXITS 1**, same command: npm injects `npm_package_*` a probe build needs → [npm-run-vs-node](reference_npm-run-and-bare-node-give-different-verdicts.md). 🔑the BARE run lies, alarmingly.
- 🔴🔥**NAMING AN ANNOTATION IN DOCBLOCK PROSE MAKES IT ONE**: "Declared with @uses" parsed as an EMPTY `@uses`, job red → [annotation-in-prose](reference_naming-an-annotation-in-docblock-prose-makes-it-an-annotation.md). 🔑`--no-coverage` sees neither this nor risky tests.
- 🔴🔥**A TEST READING A SIBLING CHECKOUT IS NOT EVIDENCE**: drift reported BOTH ways in an hour → [sibling-not-evidence](reference_a-test-reading-a-sibling-checkout-is-not-evidence.md). 🔑ask the REMOTE.

### Silent no-ops and hollow green (now in patterns.md)

- 🔴🔥**style-loader INLINES A STYLESHEET INTO THE JS**: 80.9% of a 2 MB bundle was one CSS file → [css-as-js](reference_style-loader-inlines-a-stylesheet-into-an-always-loaded-script.md). 🔑attribute via the `.js.map`.
- 🔴**A FORM RENDERING BEFORE ITS FETCH LANDS DISCARDS YOUR INPUT**; presents as a broken SAVE path → [form-resets](reference_a-form-that-renders-before-its-fetch-lands-discards-what-you-type.md). 🔑retry after 5s.
- 🔴🔥**A COMMITTED *GENERATED* BLOB IS BUILT AT BRANCH TIME AND GOES STALE**, reddening `development` → [generated-blob-stale](reference_a-committed-generated-blob-goes-stale-on-the-branch.md). 🔑rebase onto the base BEFORE verifying local green.
- 🔴🔥**A PAGE TEMPLATE DROPS A PARAM IT DOES NOT DECLARE**: the placeholder AND the `params` entry are both needed → [template-drops-param](reference_a-page-template-drops-a-param-it-does-not-declare.md). 🔑a manifest edit whose PARITY CHECK STILL PASSES did nothing.
- 🔴🔥**A NULLABLE FLAG SET ONLY INSIDE A LOOP IS `null` WHEN THE LOOP NEVER RUNS** → [three-meanings](reference_one-nullable-flag-carrying-three-meanings-spins-forever.md). 🔑test `asked===0` BEFORE `answered===0`.
- 🔴🔥**THE NODE I TESTED IS NOT THE NODE THAT RUNS**: the e2e-proven one is in ZERO live flows → [tested-not-run](reference_the-node-i-tested-is-not-the-node-that-runs.md). 🔑tally `nodes[].type` across live flows.
- 🔴🔥**NO `type:"integration"` WIDGET CAN RENDER ON CI**: OR gitignores `/js/`, CI runs composer only → [no-widget-on-ci](reference_no-integration-widget-can-render-on-ci.md). 🔑PROBE `integrations.has(id)` and skip with the reason.
- 🔴🔥**A CROSS-APP LEAF'S JS HALF IS NEVER LOADED**: gate-24 green, renders NOTHING → [leaf-js-never-loaded](reference_a-cross-app-leafs-js-half-was-never-loaded.md). 🔑`requiredApp` on a widget WORKS.
- 🔴🔥**AN ORPHANED *READ* CAPABILITY CLEARS BOTH ORPHAN GATES**: 950 tested lines, NO caller → [orphan-read-gap](reference_an-orphaned-read-capability-falls-between-two-gates.md). 🔑all-`@e2e exclude` IS the finding.

### Tests and fakes that cannot fail (now in hub_tests-that-cannot-fail.md)

- 🔴🔥**AN E2E ASSERTING ENGLISH LABELS FAILS ON A DUTCH INSTANCE**: 5 of 7 red on a CORRECT nav → [e2e-english-only](reference_an-e2e-that-asserts-english-fails-on-a-dutch-instance.md). 🔑CI is English; assert ids, and check `occ user:setting admin core lang` first.
- 🔴**AN INNER `expect` TIMEOUT == THE TEST BUDGET NEVER FIRES**: bare timeout, no assertion, reads as flake → [inner-timeout](reference_an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire.md).
- 🔴🔥**FIX THE LOCATOR, NOT THE SPEC CI NAMED** → [fix-the-locator](reference_fix-the-locator-not-the-spec-that-failed.md). 🔑the named spec is often a victim of a shared locator, not the cause.
- 🔴🔥**A SKIP HUNTED A *TAB* THE MANIFEST DECLARES AS AN INLINE *WIDGET*** → [tab-is-a-widget](reference_a-skip-hunting-a-tab-that-is-really-a-widget.md). 🔑a skip count that DIFFERS between two runs of ONE commit is a broken predicate, not flake; `aria-label` REPLACES text for getByRole name.
- 🔴🔥**PLAYWRIGHT's `request.newContext()` INHERITS `use.storageState`** (412 not 401) and withholds `httpCredentials` without a WWW-Authenticate → [pw-request-auth](reference_a-playwright-request-context-inherits-the-admin-session.md). 🔑`send:'always'`; test authz with GET, CSRF beats the guard on POST.

### Blast radius and references (now in hub_blast-radius.md)

- 🔴🔥**A SLUG RENAME HAS NINE HIDING PLACES, RETIRING A SCHEMA SIX**; the import never removes the old row; `ci-seed.sh` exits BEFORE playwright (missed 4×) → [nine-places](reference_renaming-a-schema-slug-has-nine-hiding-places.md) · [six-places](reference_retiring-a-schema-has-six-places-to-follow-it.md) · [not-the-urls](reference_a-schema-rename-that-moves-the-declaration-but-not-the-urls.md) · [seed-slug](reference_the-seed-required-schema-list-is-a-slug-renames-ninth-hiding-place.md) · [decoys](reference_a-slug-rename-hides-in-array-keys-and-decoy-vocabularies.md). 🔑grep case-insensitively; slugs ≤36 chars; `contract` is also a GDPR basis.
- 🔴🔥**RETIRING A SURFACE LEAVES A STALE E2E, A DEAD LAYOUT KEY AND ITS CSS** → [retired-leaves-two](reference_a-retired-surface-leaves-a-stale-e2e-and-a-dead-layout-key.md) · [css-left-behind](reference_a-retired-surface-leaves-its-css-behind.md). 🔑READ `error-context.md` FIRST.
- 🔴🔥**CONSOLIDATE-VS-NAMESPACE TURNS ON A SHARED IDENTITY KEY** (bsn, kvkNumber), not field count → [identity-key](reference_a-shared-identity-key-decides-consolidate-vs-namespace.md). 🔑`email` is too weak.
- 🔴🔥**THE SCHEMA COLLISION COUNT WAS WRONG 3 WAYS: 40→35→27→24** → [collision-count](reference_counting-schema-collisions-was-wrong-three-times.md). 🔑read the `slug` FIELD, not the key.
- 🔴🔥**A WRONG MEASUREMENT BEATS NO EXEMPTION LIST ONLY IF IT IS RIGHT**: excused 4 apps → [wrong-measurement](reference_a-wrong-measurement-is-worse-than-a-short-exemption-list.md). 🔑prefer the VISIBLE failure.

### Gates and process (now in hub_release-and-branch-protection.md)

- 🔴**`/apps/<id>/css/x.css` IS THE SPA SHELL, `text/html`, STATUS 200** → [css-url-shell](reference_a-css-url-under-apps-appid-returns-the-spa-shell.md). 🔑check `%{content_type}`; use `generateFilePath()`.
- 🔴🔥**ARCHIVING A CHANGE DOES NOT SYNC ITS SPEC** → [archive-buries-reqs](reference_archiving-a-change-without-syncing-buries-its-requirements.md). 🔑`grep -c REQ-<PREFIX> openspec/specs/<cap>/` BEFORE `git mv`; nothing reports a buried requirement.
- 🔴🔥**A DELTA GATE WITH THE WRONG BASE INSPECTS NOTHING AND CALLS IT A PASS** (16,29,47,48,61) → [delta-gates-need-base](reference_the-five-delta-gates-report-not-applicable-without-a-base.md) · [gate16-env-base](reference_gate-16-takes-its-base-from-an-env-var-not-a-flag.md). 🔑read the COUNT INSPECTED first.
- 🔴**gate-26 NEEDLES THE COMPONENT'S FILE STEM, NOT THE MANIFEST PAGE ID** → [gate26-stem](reference_gate-26-matches-the-component-file-stem-not-the-manifest-page-id.md). 🔑add a test to `page-components.spec.ts`; an unknown subpath answers 200 with the SPA SHELL.
- 🔴🔥**RETIRING A MENU ENTRY GOES GREEN ON EVERY GATE AND REDS THE E2E**: gate-53 reads the MANIFEST, not the spec → [nav-removal-e2e](reference_retiring-a-menu-entry-breaks-the-e2e-that-asserts-it.md). 🔑grep tests/e2e for the route AND label FIRST.
- 🔴🔥**AN APPHOST ROUTE NEEDS TWO STEPS**: declare AND bind; one alone = dispatch-time 500 → [apphost-two-steps](reference_an-apphost-route-needs-two-steps-declaring-it-and-binding-it.md). 🔑needs an `observability` block.
- 🔴🔥**A GATE THAT SKIPS FAILS THE JOB UNDER `require-full-coverage`** → [skip-is-failure](reference_a-skip-under-require-full-coverage-is-a-job-failure.md). 🔑discover input by SHAPE not path; sweep for rc!=0.
- 🔴🔥**A NEW FULL-TREE GATE REDDENS EVERY BRANCH CUT BEFORE IT** → [full-tree-gate](reference_a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix.md) · [stale-dev-green](reference_a-green-development-may-simply-not-have-run.md).

### Environment and ops (now in dev-environment.md)

- 🔴**`df /home` IS NOT DOCKER'S DISK** (250 GB VM disk) → [docker-vm-disk](reference_docker-desktop-images-do-not-live-on-home.md). 🔑`docker run --rm alpine df -h /`.
- 🔴🔥**A CSRF-GUARDED *GET* ANSWERS 412 AS VALID JSON**, every asserted field `undefined` → [csrf-get-undefined](reference_a-csrf-guarded-get-returns-valid-json-with-none-of-the-fields.md). 🔑`page.request`+`harvestToken`; PROBE the body.

### Hubs and long-standing files (now in hub_platform.md)

- 🔴🔥**A NAV GROUP'S CHILDREN IGNORED THEIR `order`** → [nav-child-order](reference_a-nav-groups-children-ignored-their-order.md). ✅nv#990. 🔑the local nc-vue checkout is NOT what apps run; verify the installed dist.
- 🔴**ESLINT-CLEAN IS NOT PRETTIER-CLEAN**; apps run BOTH → [eslint-vs-prettier](reference_eslint-clean-is-not-prettier-clean.md). 🔑prettier FIRST, then eslint.
