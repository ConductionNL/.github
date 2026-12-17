---
name: hub_release-and-branch-protection
description: "Releases, tags, the App Store, branch protection rulesets, development → beta → main promotion"
metadata:
  node_type: hub
  type: reference
  originSessionId: 91c83070-fa2a-49cd-8eba-6afec021984f
  modified: 2026-11-05T10:45:29.451Z
  visibility: public
---

# Hub: release, branch protection and the App Store

**Belongs here:** anything about publishing a version or what a protected branch allows.
**Not here:** reading CI checks → [[hub_ci-lies]]; gate scripts → [[dead-gates]]

## From the MEMORY.md index (moved 2026-10-15)
- 🔴🔥**A MAJOR VERSION NEEDS RUBEN'S EXPLICIT PERMISSION** (09-19, nc-vue 3.0.0 shipped unreviewed) → [major-needs-permission](feedback_a-major-version-needs-the-users-explicit-permission.md). 🔑never move a range across `^2`→`^3` unasked.

Moved out of MEMORY.md 2026-08-31 to keep the index under its load limit.
Every link below is live; nothing here was dropped.

- 🔴🔥**A LICENCE OVERRIDE THAT WAS TRUE ONCE BECOMES A LIE**: apexcharts left MIT at **6.0.0**, override still said "checker misreads it" → gate green on non-OSS → [license-override-stale](reference_a-license-override-that-was-true-once-is-now-a-lie.md). 🔑verify against the CURRENT locked version.
- 🔴🔥**`--admin` BYPASSES THE WHOLE RULESET, INCLUDING `deletion`**: with `delete_branch_on_merge`, a beta→main merge DELETED protected `beta` (9/21 repos were primed) → [admin-deletes-branch](reference_an-admin-merge-deletes-the-protected-branch-it-promoted.md). 🔑a `compare` 404 means a MISSING BRANCH, not "in sync".
- 🔴🔥**A RULESET'S REVIEW REQUIREMENT IS INVISIBLE TO `/branches/{b}/protection`** → [ruleset-invisible](reference_a-ruleset-review-requirement-is-invisible-to-the-protection-api.md). 🔑read `repos/{r}/rulesets`.
- 🔴🔥**DEPENDABOT READS ITS CONFIG FROM THE *DEFAULT* BRANCH ONLY** — `target-branch` on development is inert; 41 PRs aimed at main → [dependabot-default-branch](reference_dependabot-reads-its-config-from-the-default-branch-only.md). 🔑read `baseRefName`.
- 🔴🔥**THE APP STORE THROTTLES THE WHOLE FLEET: `beta / release` dies at UPLOAD with HTTP 429, waits of 6-7.5h** → [appstore-429](reference_the-app-store-throttles-the-whole-fleets-releases.md). 🔑NOT the signing failure — open the STEP; one account budget for 21 apps.
- 🔴🔥**A BOT BACKLOG THAT ONLY GROWS MEANS MERGING IS IMPOSSIBLE** → [release-loop](reference_the-release-loop-opens-prs-nobody-merges.md) (**GREEN + BLOCKED = a check that never RAN**) · [bot-pr](reference_a-bot-pr-aimed-at-a-protected-branch-can-never-merge.md).
- 🔴🔥**PUBLIC-REPO ACTIONS MINUTES ARE $0** → [minutes-free](reference_public-repo-actions-minutes-are-free.md). Ceiling = 60 CONCURRENT jobs. ⚠️**hydra CI DISABLED 08-24 → RE-ENABLE 09-01.**
- 🔴**CANCELLING A PUSH RUN ON AN INTEGRATION BRANCH LEAVES NO VERDICT**: 7/21 apps had none. ✅#597.

- 🔴🔥 **A `development → beta` PROMOTION PUBLISHES NOTHING AN APP CAN INSTALL**: it lands on the `beta` dist-tag at a version BELOW `latest` (2.21.0-beta.20 vs latest 2.28.0, measured 2026-09-01). `beta → main` is the step that publishes `latest`, and it is routine (5 recent "promote beta to main" PRs). → [[nextcloud-vue-uses-beta-branch]]. 🔑 verify a release by UNPACKING it (`npm pack pkg@v`), never by its number.

## Moved from MEMORY.md 2026-09-07 (verbatim)

- 🔴**nc-vue 2.36.4 DELETED `CnSuggestFeatureModal`**; the CTA is an `<a>` (role LINK) → [suggest-is-a-link](reference_nc-vue-2364-deleted-the-suggest-feature-modal.md). 🔑8 apps red on `getByRole('button')`.
- 🔴**SpecTag ONLY CHECKS A TAG EXISTS, NEVER THAT IT RESOLVES** → [spec-from-siblings](reference_deriving-a-spec-tag-from-sibling-evidence.md).
- 🔴**A PSALM BASELINE HOLDS 3 THINGS: STALE, STUB-GAP, REAL BUG** → [psalm-baseline](reference_a-psalm-baseline-holds-three-different-things.md).
- 🔴🔥**A SHARED ROUTE TABLE DECLARED A ROUTE 3 APPS COULD NOT SERVE** → [route-without-controller](reference_a-shared-route-table-declares-routes-the-app-cannot-serve.md). 🔑a 412 is CSRF, NOT a working store.

## Moved out of the MEMORY.md index 2026-09-08

The index hit its size budget. These entries are verbatim what it used to say; the linked reference file is always the fuller account.

- 🔴**`/apps/<id>/css/x.css` IS THE SPA SHELL, `text/html`, STATUS 200** → [css-url-shell](reference_a-css-url-under-apps-appid-returns-the-spa-shell.md). 🔑check `%{content_type}`; use `generateFilePath()`.
- 🔴🔥**ARCHIVING A CHANGE DOES NOT SYNC ITS SPEC** → [archive-buries-reqs](reference_archiving-a-change-without-syncing-buries-its-requirements.md). 🔑`grep -c REQ-<PREFIX> openspec/specs/<cap>/` BEFORE `git mv`; nothing reports a buried requirement.
- 🔴🔥**A DELTA GATE WITH THE WRONG BASE INSPECTS NOTHING AND CALLS IT A PASS** (16,29,47,48,61) → [delta-gates-need-base](reference_the-five-delta-gates-report-not-applicable-without-a-base.md) · [gate16-env-base](reference_gate-16-takes-its-base-from-an-env-var-not-a-flag.md). 🔑read the COUNT INSPECTED first.
- 🔴**gate-26 NEEDLES THE COMPONENT'S FILE STEM, NOT THE MANIFEST PAGE ID** → [gate26-stem](reference_gate-26-matches-the-component-file-stem-not-the-manifest-page-id.md). 🔑add a test to `page-components.spec.ts`; an unknown subpath answers 200 with the SPA SHELL.
- 🔴🔥**RETIRING A MENU ENTRY GOES GREEN ON EVERY GATE AND REDS THE E2E**: gate-53 reads the MANIFEST, not the spec → [nav-removal-e2e](reference_retiring-a-menu-entry-breaks-the-e2e-that-asserts-it.md). 🔑grep tests/e2e for the route AND label FIRST.
- 🔴🔥**AN APPHOST ROUTE NEEDS TWO STEPS**: declare AND bind; one alone = dispatch-time 500 → [apphost-two-steps](reference_an-apphost-route-needs-two-steps-declaring-it-and-binding-it.md). 🔑needs an `observability` block.
- 🔴🔥**A GATE THAT SKIPS FAILS THE JOB UNDER `require-full-coverage`** → [skip-is-failure](reference_a-skip-under-require-full-coverage-is-a-job-failure.md). 🔑discover input by SHAPE not path; sweep for rc!=0.
- 🔴🔥**A NEW FULL-TREE GATE REDDENS EVERY BRANCH CUT BEFORE IT** → [full-tree-gate](reference_a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix.md) · [stale-dev-green](reference_a-green-development-may-simply-not-have-run.md).

## Moved out of the MEMORY.md index 2026-09-08 (second pass)

The index hit its budget again; several sessions write to it now. Verbatim:

- 🔴🔥**A GATE FINDING IS A QUESTION, NOT AN INSTRUCTION**: wiring gate-57's orphans would have shipped a route DELETING audit records → [gate-question](reference_a-gate-finding-is-a-question-not-an-instruction.md).
- 🔴🔥**13 MIGRATIONS SHIPPED GREEN AND HAD NEVER RUN** → [upgrade-runs-repair](reference_occ-upgrade-is-the-only-thing-that-runs-a-repair-step.md). 🔑a repair step runs at `occ upgrade` and nowhere else, and warns without failing.

## Moved from MEMORY.md 2026-09-09 (router over budget)

- 🔴🔥**A `gh run rerun` REPLAYS THE OLD WORKFLOW SNAPSHOT**: my shared-workflow fix was on `main` and the re-run still ran the old runner → [rerun-replays-old](reference_a-github-re-run-replays-the-old-workflow-snapshot.md). 🔑PUSH a commit; give a changed step a CHANGED OUTPUT LINE.
- 🔴🔥**A QUARANTINE DIRECTORY RELIED ON THE NON-RECURSION I REMOVED**: my own comment named the dir; I never opened its README → [quarantine-discovery](reference_a-quarantine-directory-relies-on-the-discovery-rule-you-are-changing.md). 🔑both available fixes bad = the RUNNER is wrong.

🔴**A RELEASE `sync` PR ALMOST ALWAYS CARRIES NO CODE**: 65 of the fleet's 129 open PRs were release automation and `main` was ahead by 0 files in 20 of 21 repos → [sync-carries-nothing](reference_a-release-sync-pr-usually-carries-no-code.md). 🔑the PR's own `changed_files` reads from a STALE merge base.

## Moved out of the MEMORY.md index 2026-09-10

The index hit its size budget again. Verbatim what it used to say; the linked reference is the fuller account.

- 🔴**A RELEASE `sync` PR ALMOST ALWAYS CARRIES NO CODE**: 65 of the fleet's 129 open PRs were release automation and `main` was ahead by 0 files in 20 of 21 repos → [sync-carries-nothing](reference_a-release-sync-pr-usually-carries-no-code.md). 🔑the PR's own `changed_files` reads from a STALE merge base.
- 🔴🔥**AFTER ANY MERGE CHECK THE DEVELOPMENT PUSH RUN**: `development` stayed red 9h and took 3 more merges (phpmd `StaticAccess` from a new static helper) → [static-helper-reddens-dev](reference_a-new-static-helper-reddens-development-through-phpmd.md).

## Moved out of MEMORY.md on 2026-09-19 (verbatim, to make room for the major-version rule)
- 🔴**A PORTED FILE INHERITS THE TARGET REPO'S CHECKS**: the dexie guard passed in hermiq, failed buildiq's `prettier` gate; hermiq's own format job was ALREADY red so it hid the 16th file → [ported-file-checks](reference_porting-a-file-between-repos-inherits-the-target-repos-checks.md). 🔑an already-red job cannot tell you that you made it worse: diff the job's FILES, not its conclusion.
- 🔴**DESIGN-SYSTEM HAS NO `development`; MERGING TO `main` IS THE npm RELEASE**, and the org gate is red on every feat PR there → [ds-release-flow](reference_design-system-release-and-branch-flow.md). 🔑website `development` push = production deploy.

## Moved from MEMORY.md (2026-09-19, size budget)

- 🔴🔥**A NEW GATE SHIPS AS `_warn`, NOT BLOCKING**: I merged 112+113 blocking; they fail 14 of 21 repos on inherited debt → [warn-first](feedback_a-new-gate-ships-as-a-warning-first.md). 🔑ALL 21 set `enable-hydra-gates:true` and CI resolves @main, so a merge is fleet-wide THAT MINUTE. Measure ENABLEMENT, not just findings.

- 🔴🔥**MERGE A RELEASE BUMP, NEVER CLOSE IT**: merging TERMINATES; closing left **20 of 21** repos behind their own tags, and I closed ~86 on the old advice → [bump-terminates](reference_merging-a-release-bump-pr-terminates.md).
- 🔴**nc-vue `package.json` SAYS 2.0.5 ON BOTH BRANCHES WHILE npm SERVES 3.4.0**; I read that as "development is dead" and nearly based a PR on the wrong branch → [pkgjson-not-the-version](reference_nextcloud-vue-package-json-version-is-not-the-released-version.md). 🔑diff the FILE vs node_modules.
- 🔴🔥**AN EXPIRED ORG PAT TOOK EVERY FLEET RELEASE OFFLINE FOR TWO DAYS**: `secrets.X || github.token` tests for the EMPTY STRING, so a dead `FLEET_DISPATCH_TOKEN` passed the fallback → [expired-org-pat](reference_an-expired-org-pat-took-every-fleet-release-offline.md). 🔑check secret `updated_at` when a fleet workflow dies on a DATE; `--log-failed` was empty, use the jobs/logs API.
- 🔴**nc-vue RELEASES PUBLISH BY OIDC, SO THE DEAD `NPM_TOKEN` BLOCKS ONLY retag/deprecate** → [oidc-publish](reference_nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases.md). 🔑`development`→`main` is gate-refused (use `hotfix/*`); MERGE, never squash, or semantic-release cuts nothing.

## Added 2026-09-22
- 🔴🔥**A FAILED PUBLISH LEAVES THE TAG, SO `gh run rerun` EXITS 0 AND PUBLISHES NOTHING**: npm died on a sigstore 422 AFTER semantic-release pushed `...-v3.50.2`; the re-run read the tag as "already released", logged "no relevant changes", went GREEN, and npm stayed on 3.50.1 → [rerun-publishes-nothing](reference_a-failed-publish-leaves-the-tag-so-the-rerun-publishes-nothing.md). 🔑the REGISTRY is the authority, never the run conclusion: `npm view <pkg> versions --json | tail`. Fix = delete the remote tag (record the sha), then `gh workflow run`. A local `npm publish` is NOT a fallback under OIDC trusted publishing.

## Moved from MEMORY.md on 2026-09-28 (router over budget)
- 🔴🔥**A MAJOR STRANDS A FLEET THAT PINS THE OLD ONE**: nc-vue cut 3.0.0 from one honest `!` commit; 5 releases shipped where no app could see them → [major-strands-fleet](reference_a-major-version-strands-a-fleet-that-pins-the-old-one.md). 🔑fix the TAGS not the code; `latest` moves itself on the next publish.

## Moved out of the MEMORY.md index 2026-10-01
- 🔴🔥**A LOCAL GATE RUN AND CI ENABLE DIFFERENT GATE SETS**: 13 lanes green locally, 35 of 51 PRs red in CI on schema-l10n keys, gate-101 seed rows, gate-7 IDOR → [local-vs-ci-gates](reference_a-local-gate-run-and-ci-enable-different-gate-sets.md). 🔑read CI ONCE per PR at lane end; run check:schema-l10n and gate-101 standalone before push.
- 🔴🔥**openregister + opencatalogi STORE CERTIFICATES ARE REVOKED**: beta uploads fail since ~09-22 while tags move; store serves 2.1.16-beta → [certs-revoked](reference_openregister-and-opencatalogi-store-certificates-revoked.md). 🔑check apps.json, not the tag.


## Moved from MEMORY.md (2026-10-09 compaction)
- 🔴**A HYDRA-COMPLIANT ISSUE IS WHATEVER `openspec-sync.yml` MATCHES**: exact title `[OpenSpec] <change>`, body overwritten from proposal `## Summary` + tasks; skill text differs → [hydra-issue](reference_hydra-issue-compliance-is-the-sync-workflows-title-match.md).
- 🔴**nextcloud-vue DOCS DEPLOY ONLY FROM main (development → beta → main); one `{word}` in MDX freezes the site for weeks** → [docs-deploy](reference_nextcloud-vue-docs-deploy-from-main-through-beta.md).
- 🔴**THE CLASSIFIER CAN DENY ADMIN MERGES AS "Merge Without Review"**: stalled site-parity ~20 h → [classifier-merge](reference_classifier-blocks-unreviewed-admin-merge.md). 🔑stop, keep PRs ready, ask Ruben once.
- 🔴**CLASSIC PROTECTION IS BYPASSED BY REPO ADMINS ONLY**: Developers-team maintainers (Wilco) couldn't force merge; classic on `development` moved into org rulesets 26605662/26605907 for 14 apps on 2026-11-05 → [rulesets-only](reference_development-protection-is-org-rulesets-only-so-developers-can-bypass.md). 🔑check BOTH layers; never re-add classic.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (80)

- [[a-major-version-needs-the-users-explicit-permission]]: Ruben, 2026-09-19 - never publish or adopt a major version without him explicitly allowing it; a BREAKING CHANGE footer silently took @conduction/nextcloud-vue to 3.x and fourteen apps followed.
- [[a-new-gate-ships-as-a-warning-first]]: I merged gates 112 and 113 blocking; they would fail 14 of 21 repos on inherited debt, and the codebase already told me not to.
- [[admin-merge-when-every-red-is-inherited]]: Ruben 9 Oct 2026 (decision 125): the coordinator may admin-merge a PR whose every red check is also red on development, with local checks green
- [[automerge-on-green-verification]]: Ruben 16 Dec 2026 - \"yes lets automerge on green verification\": every PR, promotions included, is merged as soon as a non-author lane VERIFIED it green at its current head; not for holds, release PRs, or PRs that need a refused check overridden
- [[coordinator-merges-release-bump-prs]]: Cloud builders cannot admin-merge release workflow bump PRs (the cloud classifier refuses them as undermining oversight), so the coordinator merges the chore(release) version bumps into development each round (Ruben 23 Nov 2026).
- [[develop-on-main-with-stable-version-branches]]: Ruben 2026-11-09: from 08:00 Amsterdam that day Conduction develops on main with Nextcloud-style stableX.Y version branches; development and beta are locked then deleted after 30 days; pilot openregister first
- [[finish-and-go-green-on-the-feature-branch-before-the-pr]]: Ruben 15 Dec 2026 - work on a feature branch, finish and test it there, and get it green locally with the full check before the PR to main; no PR or MERGE PLEASE while red, PRs on the same file go as one PR
- [[full-control-to-merge-and-close-prs]]: 1 Nov 2026 Ruben: 'you may merge and close any PR on my name, take full control' - standing authority to merge or close any PR authored under his GitHub account, still bounded by verification and the private-advisory rules
- [[main-branch-default-is-security]]: Keeping `main` as the GitHub default branch (while devs work on `development`) is deliberate — do NOT propose flipping it; PRs going through development is the point
- [[nextcloud-vue-stays-on-development]]: nextcloud-vue feature PRs go to development, NEVER main; apps consume development via the @dev npm dist-tag (2.x.y-dev.N, #2736). Sessions drifted onto main twice (206 commits by 30 Nov, 118 by 3 Dec), turning main→beta red
- [[nextcloud-vue-uses-beta-branch]]: Org branch-protection workflow blocks PRs to `beta` unless source is `development`/`main`/`hotfix/*`; feat/* PRs must target `development` first
- [[release-promotions-merge-on-tree-identity]]: A development→beta or beta→main release PR whose tree equals the CI-tested development tree is admin-merged at once, not after CI re-runs (Ruben 16 Oct 2026)
- [[ruben-authorised-npm-promotion-merges-and-purge]]: On 30 Oct 2026 Ruben authorised the coordinator to promote nc-vue beta→main (npm), merge any PR in any repo it needs, and run the :8080 data purge
- [[appstore-dev-notice-2026-06-09]]: Fleet App Store dev-notice (not for production before 12 June 2026) committed to info.xml on main + patch releases triggered
- [[fleet-promotion-runbook-2026-08-30]]: How to promote fleet apps development->beta->main, why it is the only thing that drains the alert backlog, and the two traps that make it go wrong. 10 apps started 2026-08-30; 11 wait on signing certificates.
- [[org-rulesets]]: ConductionNL org rulesets — and the MEASURED state: development requires NO status check at all, which the intended config below does not say
- [[a-bot-pr-aimed-at-a-protected-branch-can-never-merge]]: dependabot with no target-branch opens against the DEFAULT branch; where that is main, branch protection refuses it forever and the PRs accumulate
- [[a-bundle-over-budget-fails-the-release-run-so-no-unstable-build-ships]]: When an app's webpack bundle creeps past its size budget on development, the Release workflow fails at the frontend build and no unstable release is published, so tenant pins and rehearsals silently miss every later merge (portaliq, 14 to 15 Oct 2026)
- [[a-failed-publish-leaves-the-tag-so-the-rerun-publishes-nothing]]: semantic-release pushed the version tag before npm publish failed, so gh run rerun exited 0 having released nothing and the registry stayed a version behind
- [[a-gate-finding-is-a-question-not-an-instruction]]: gate-57 named 7 "orphaned write capabilities"; wiring all 7 would have shipped a route that deletes tamper-evident audit records
- [[a-github-re-run-replays-the-old-workflow-snapshot]]: I merged a fix to the shared quality.yml, re-ran the failing job, and it ran the OLD runner: a re-run cannot prove a reusable-workflow fix.
- [[a-green-development-may-simply-not-have-run]]: a PR fails a gate its base branch 'passes' — because the base has not run since the gate shipped; update-branch says already-up-to-date and the debt is real
- [[a-green-nextcloud-vue-release-can-publish-nothing]]: A nextcloud-vue release.yml run can end green, log 'published', push its git tag, and still leave the version absent from the npm registry (404, dev tag unmoved); a plain re-dispatch then releases nothing because the tag exists (8 Dec 2026, dev.74).
- [[a-license-override-that-was-true-once-is-now-a-lie]]: apexcharts left MIT at 6.0.0; openregister's .license-overrides.json still claimed \"License is MIT, checker misreads it\", so the licence gate reported green on a non-OSS dependency.
- [[a-local-gate-run-and-ci-enable-different-gate-sets]]: learniq build 2026-09-26: 13 lanes ran composer check:strict, npm lint/format/l10n and run-hydra-gates.sh green, then a one-time CI read found 35 of 51 PRs red on NEW findings: check:schema-l10n keys (26 PRs), hydra gate-101 demo-data seed rows (19), gate-51 property titles and coverage drops (5 each), gate-7 no-admin-idor on 4 portaliq PRs. gate-101 never ran locally. Read CI once per PR at the end of a lane.
- [[a-major-version-strands-a-fleet-that-pins-the-old-one]]: @conduction/nextcloud-vue cut 3.0.0 from one honest breaking commit and five releases then shipped where no app could see them; deleting the release tags was the fix, not reverting the code.
- [[a-merge-into-nc-vue-development-restarts-the-running-promotion-ci]]: Every merge into nextcloud-vue development while a development-to-beta promotion PR is running its full CI restarts that CI, so promotions finish only when other sessions hold their nc-vue merges, and windows take new nc-vue work from a local pack instead.
- [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]]: gate-96 shipped mid-day and is FULL-TREE, so every branch cut before development's cleanup went red on content its author never touched — the fix is update-branch, not a code change
- [[a-new-static-helper-reddens-development-through-phpmd]]: Adding a stateless static helper and calling it from services trips phpmd StaticAccess on every caller; a file already baselined for other rules is NOT baselined for this one.
- [[a-psalm-baseline-holds-three-different-things]]: A Psalm baseline mixes stale entries, stub/environment gaps and real bugs. Emptying it and re-running sorts them in one command; the fleet's 318 suppressions were all three at once.
- [[a-quarantine-directory-relies-on-the-discovery-rule-you-are-changing]]: I made the Newman runner recurse to close a coverage gap, and it executed buildiq's deliberately quarantined collection, whose README documented the non-recursion I removed.
- [[a-release-bump-push-times-out-when-main-is-far-behind]]: A release fails at 'Commit the version bump' with 'workflows scope may be required' (a timeout) when the app's main is thousands of commits behind development; no token fixes it, bringing main up does.
- [[a-release-sync-pr-usually-carries-no-code]]: The fleet's "sync main/beta back into development" PRs almost always carry zero content; measure compare/development...main ahead_by before treating one as drift, and never squash one
- [[a-release-workflow-that-releases-its-own-bump]]: The shared release.yml opened a version-bump PR whose MERGE re-triggered it — 91% of opencatalogi's development history was the workflow reacting to itself; fixed by a job-level if in ConductionNL/.github#532
- [[a-ruleset-review-requirement-is-invisible-to-the-protection-api]]: A repo RULESET requiring an approving review does not appear in /branches/{b}/protection, which reports reviews as none — so a green auto-merge PR blocks forever with no visible cause.
- [[a-shared-route-table-declares-routes-the-app-cannot-serve]]: Routes::standard() declared /api/store/items for every AppHost app, but only Bootstrap::register() bound the controller, so three apps returned 500.
- [[a-skip-under-require-full-coverage-is-a-job-failure]]: A hydra gate that SKIPS for wiring reasons fails the job outright when require-full-coverage is set, so a narrow input path turns a new gate into a red build
- [[an-admin-merge-deletes-the-protected-branch-it-promoted]]: delete_branch_on_merge plus an --admin merge removed opencatalogi's protected `beta` branch — the promotion model uses long-lived branches as PR heads, so auto-delete eats a release branch
- [[an-app-store-outage-reads-as-an-invalid-tar-gz]]: On 2026-10-11 apps.nextcloud.com rejected a valid pipelinq package three times as \"not a valid tar.gz archive\" because the store had published nothing from anyone for ~15 h; check store-wide activity before debugging the package
- [[an-apphost-route-needs-two-steps-declaring-it-and-binding-it]]: Routes::standard() DECLARES health#index/metrics#index; Bootstrap::register() BINDS them. larpinq did the first only, so both were dispatch-time 500s. The fix is never to write the controller.
- [[an-expired-org-pat-took-every-fleet-release-offline]]: FLEET_DISPATCH_TOKEN expired 30 days after it was set and every release run in the fleet failed at 'Open the version-bump pull request'; the secrets-fallback only covered an ABSENT secret, and the step sat above packaging.
- [[an-org-ruleset-context-is-required-on-every-repo-it-targets]]: An org ruleset has one repository condition, so a status context added to it becomes required on every targeted repo, including repos whose workflow never emits it; org rulesets also silently drop a description
- [[archiving-a-change-without-syncing-buries-its-requirements]]: opsx archiving is a git mv, but the delta spec does NOT reach openspec/specs automatically; archive first and the requirements leave the canonical spec with nothing reporting it.
- [[classifier-blocks-unreviewed-admin-merge]]: The auto-mode classifier can deny `gh pr merge --admin` (and even messages telling lanes to merge development) as \"Merge Without Review\"; stop and ask Ruben, he re-authorised it 2026-10-02.
- [[codeberg-beta-channel-semrel]]: semantic-release beta/nightly channel needs the stable tag reachable from the beta branch, else it downgrades
- [[dependabot-reads-its-config-from-the-default-branch-only]]: Dependabot reads .github/dependabot.yml from the repository's DEFAULT branch only, so a target-branch set on development is never read — 41 fleet PRs were opened against main, where branch-protection refused every one
- [[deriving-a-spec-tag-from-sibling-evidence]]: The SpecTag sniff only checks an @spec tag EXISTS, never that it resolves, so clearing 435 warnings by pasting any path satisfies the gate and ships 435 unverified claims
- [[design-system-release-and-branch-flow]]: How @conduction/docusaurus-preset actually ships, and why the org branch gate is red on every design-system feature PR.
- [[development-protection-is-org-rulesets-only-so-developers-can-bypass]]: Classic branch protection can only be bypassed by REPO ADMINS, so Developers-team maintainers (Wilco) could not force merge; on 2026-11-05 classic protection on development was moved into org rulesets for 14 apps
- [[docs-deploy-documentation-branch]]: SUPERSEDED for portaliq (and likely others): docs now publish on push to main (was development until 12 Dec) via GitHub Actions, and [skip ci] merges SKIP that publish; dispatch documentation.yml by hand
- [[exapp-sidecar-ruleset]]: valtimo / openzaak / opentalk / openklant — repo-level rulesets were blocking admin bypass; deleted 2026-05-23, now match fleet (org-level only). Admin-merge works.
- [[fleet-main-and-stable-rulesets]]: Since 20 Nov 2026 every fleet app has a repo-level ruleset on main and stable* (no force push, no deletion, PR with 0 approvals, stale reviews dismissed, bypass in pull_request mode); before that 15 of 19 apps had NO protection on main
- [[gate-16-takes-its-base-from-an-env-var-not-a-flag]]: check_spec_coverage.py reads its base from HYDRA_GATE_BASE_REF and ignores --base, so the wrong invocation inspects nothing, prints count=0 and exits 0.
- [[gate-26-matches-the-component-file-stem-not-the-manifest-page-id]]: hydra gate-26 discovers pages from src/views before the manifest, so its needle is the .vue file stem and a spec naming the manifest page id does not satisfy it.
- [[github-actions-disabled-blocked-rulesets]]: Fleet GitHub Actions was OFF → org rulesets requiring branch-protection check blocked ALL PRs into beta/main
- [[hydra-issue-compliance-is-the-sync-workflows-title-match]]: A Hydra-compliant spec issue is defined by ConductionNL/.github openspec-sync.yml, not by the opsx-plan-to-issues skill text; hand-made issues with other titles get duplicated on merge
- [[launchpad-stable-release-and-l10n-parity-gate]]: launchpad (app-id mydash) stable-release flow on Codeberg + the l10n-parity gate's real 36-language scope
- [[merging-a-release-bump-pr-terminates]]: Merging a release version-bump PR does NOT open another one — a guard added 2026-08-21 skips the release job for a chore(release) commit, so closing bumps instead of merging them is what leaves development permanently behind its own tags.
- [[nc-vue-2364-deleted-the-suggest-feature-modal]]: nextcloud-vue 2.36.4 removed CnSuggestFeatureModal by team decision; the Features & roadmap CTA is an anchor now, so every getByRole('button') assertion broke fleet-wide
- [[ncvue-publish-min-release-age-and-github-token]]: nc-vue npm publish gotchas — dormant CI, min-release-age hold, and github push-token needs
- [[ncvue-semrel-publish-and-manual-fallback]]: nc-vue npm release — semantic-release detached-HEAD skip fix + manual-publish fallback when Codeberg runners stall
- [[nextcloud-vue-development-has-a-real-ruleset-and-an-admin-bypass]]: nextcloud-vue development requires 3 status checks; an admin bypass was added 2026-09-04 so admin merge works while CI is bottlenecked.
- [[nextcloud-vue-docs-deploy-from-main-through-beta]]: nextcloud-vue.conduction.nl deploys only on pushes to main (beta goes to /beta/); a docs change merged into development is invisible until promoted development → beta → main, and one bad MDX page on main blocks every deploy.
- [[nextcloud-vue-package-json-version-is-not-the-released-version]]: nextcloud-vue's package.json reads 2.0.5 on BOTH development and main while npm serves 3.4.0, because semantic-release tags without committing the bump — so reading package.json to judge which branch is current says the opposite of the truth
- [[nextcloud-vue-promotion-prs-always-show-release-and-deploy-docs-red]]: nextcloud-vue development-to-beta and beta-to-main promotion PRs always fail 'Release' and 'Deploy Documentation' (the release runs on the push to main), and the npm version is set by semantic-release, so watch npm instead of predicting it.
- [[nextcloud-vue-publishes-by-oidc-so-the-dead-npm-token-does-not-block-releases]]: The nextcloud-vue Release workflow publishes through OIDC trusted publishing and prints a sigstore provenance statement, so the recorded dead NPM_TOKEN blocks only the dist-tag and deprecate maintenance workflows, not releases.
- [[nextcloud-vue-reaches-npm-10-to-16-minutes-after-the-main-merge]]: A nextcloud-vue promotion to main reaches npm about 10 to 16 minutes after the merge; the publish happens in the 'Push on main' run, not the 'Release' run, so a finished Release run with no new npm version is not stuck.
- [[occ-upgrade-is-the-only-thing-that-runs-a-repair-step]]: decidiq's supersession migrations had never been executed; forcing an occ upgrade produced 18 repair warnings across five of them, none of which any test, gate or CI check had ever seen
- [[openregister-and-opencatalogi-store-certificates-revoked]]: Since ~09-22 every opencatalogi/openregister beta upload fails HTTP 400 'certificate revoked'; the store still serves 2.1.16-beta / 2.1.33-beta while beta tags keep moving
- [[or-release-pipeline-and-2.0-anomaly]]: OpenRegister release pipeline — beta=patch+1 of stable tag; 2.0.0-beta.9 is an anomaly; unpublish needs NEXTCLOUD_APPSTORE_TOKEN
- [[per-app-docs-publish-from-a-branch-nobody-pushes]]: Each app's documentation.yml deploys only on a push to a `documentation` branch that is thousands of commits stale, so docs merged to development never reach readers
- [[preset-publish-died-with-codeberg]]: @conduction/docusaurus-preset has no working release path — its semantic-release job lived on the retired Codeberg, and manual npm publish needs an OTP only the human can give
- [[prose-containing-the-tag-a-scanner-keys-on]]: An explanatory comment that wrote <version> literally in its prose made the release read \" in the\" as the app version — and the rewrite warning about it reproduced the bug
- [[public-repo-actions-minutes-are-free]]: The GitHub Actions included-minutes meter counts PRIVATE repos only — the fleet's 760k public-repo minutes are $0, so disabling fleet CI to save minutes is a no-op
- [[retiring-a-menu-entry-breaks-the-e2e-that-asserts-it]]: gate-53 green on a menu removal says the pages stay reachable; it cannot see the e2e spec that asserts the nav LINK, so development's Playwright run goes red after the merge.
- [[seven-fleet-apps-cannot-publish-a-release]]: Eight of 21 fleet apps cannot publish a release (re-measured 2026-08-31), in three distinct causes: three have no NEXTCLOUD_SIGNING_* secrets, four have a secret that is not PEM-shaped, one is App Store rate-limited. Read the per-app ##[error] line, not the rename story.
- [[the-app-store-throttles-the-whole-fleets-releases]]: The release train's beta/main PRs fail at \"Register and upload to Nextcloud App Store\" with HTTP 429 and multi-hour waits — a throttle, not the signing-credentials failure.
- [[the-issued-certificate-sits-beside-the-csr]]: Nextcloud commits the issued .crt into nextcloud/app-certificate-requests next to the .csr, so a merged certificate PR is the delivery. Two of the fleet's requests are deadlocked on a reviewer asking to delete a CSR that never existed.
- [[the-release-loop-opens-prs-nobody-merges]]: The shared release.yml opens a version-bump PR it never merges (230 accumulated), and on stable-versioned repos it computes a DOWNGRADE — .github#562
- [[the-signing-failure-is-two-different-problems]]: seven fleet apps fail Prepare signing credentials for TWO different reasons, and the workflow's own echoed script text makes a grep report the wrong one

<!-- MEMBERS:END -->
