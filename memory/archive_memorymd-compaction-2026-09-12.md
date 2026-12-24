---
name: memorymd-compaction-2026-09-12
description: MEMORY.md entries moved out verbatim on 2026-09-12 to bring the index under 12 KB (item 8 of the velocity plan); every link is preserved here
metadata:
  type: reference
  node_type: memory
  hub: hub_history
  visibility: public
---

# MEMORY.md compaction 2026-09-12

Moved verbatim from the index. Same claims, same links. The index keeps the hub pointer for each section.


### Non-negotiables (always apply)
- 🔴🔥**RE-CHECK THE DEFECT AT *MERGE* TIME**: a parallel fix landed mid-CI and my merge registered gate-111 TWICE → [recheck-at-merge](reference_re-check-the-defect-at-merge-time-not-only-at-branch-time.md). 🔑`check_gate_numbers_unique.sh` counts REGISTRATIONS, not blocks, so it stays green.
- 🔴**GLOBAL `~/.gitconfig` WAS THE RELEASE BOT 08-27→09-11** (reset by Ruben) → [bot-identity](reference_global-git-identity-is-the-release-bot.md). 🔑still set identity per clone; if global reads the bot again, REPORT it.

### The meta-lesson: instruments that lie
- 🔴🔥**THREE RED VERDICTS THAT ARE NOT YOUR CODE**: `check:strict` dies on composer's 300s timeout, hydra-gates bases on `origin/HEAD`=main not development, a drift test compares a STALE SIBLING CHECKOUT → [verifier-traps](reference_three-verifier-traps-that-fail-for-reasons-that-are-not-the-code.md).
- 🔴🔥**READ `$?`, NOT THE SUMMARY**: eslint printed `0 errors` and exited **2**, phpunit printed `OK` and exited **1** (`failOnRisky`) → [exit-code](reference_read-the-exit-code-not-the-summary-line.md). Also `gh api` puts its ERROR body on STDOUT, so "non-empty = found" called never-pushed commits merged → [gh-stdout](reference_gh-api-prints-the-error-body-to-stdout.md).
- 🔴🔥**COUNT THE CHECKS: `pass=40 skipping=7` IS NOT 47 PASSES** → [pr-cannot-prove-e2e](reference_a-pr-check-can-be-skipping-so-the-pr-cannot-prove-the-fix.md). ⚠️CHANGED 09-08: E2E now RUNS on a PR into `development` (.github#717); only `release/` and `sync/` branches are still deferred.

### Silent no-ops and hollow green
- 🔴🔥**A SCHEMA ENUM IS NOT THE ONLY ALLOWLIST**: a listener stamped `origin` through its own hardcoded list, so the new `timer` member stored as `manual` and the running timer was invisible to its own lookup → [allowlist-swallows](reference_a-value-allowlist-silently-swallows-the-new-member.md). 🔑assert on the STORED row, never the response.
- 🔴🔥**`permission` DECLARED ON BOTH `menu[]` AND `pages[]`, READ ONLY ON `menu[]`**: 4 admin surfaces served to anyone typing the URL, invisible because the NAV was correct → [perm-two-places](reference_a-permission-declared-in-two-places-and-read-in-only-one.md).
- 🔴🔥**THE iq RENAME MOVED THE NAMESPACE TOO, AND EVERY STALE BINDING FAILS *SILENTLY*** → [rename-went-dark](reference_the-fleet-rename-took-cross-app-bindings-dark-everywhere.md). 🔑13 sites dark 2 weeks; old ns NOT derivable; `class_exists` false never raises → [fqcn-needs-namespace](reference_convention-fqcn-discovery-must-read-info-xml-namespace.md).
- 🔴🔥**AN EMPTY OBJECT PROPERTY MUST BE OMITTED: OR REFUSES `{}`, `[]` AND `null`**, and its own message advises the null that fails → [omit-not-null](reference_an-empty-object-property-must-be-omitted-not-nulled.md). 🔑my #1941 followed it; EVERY status transition 500'd.
- 🔴🔥**`FlowExpression::isValid()` RETURNS TRUE FOR SCALARS, SO A GATE RULE WRITTEN AS A STRING FAILS *OPEN*** → [scalar-fails-open](reference_a-validator-that-passes-scalars-turns-a-blocking-rule-into-an-open-door.md). 🔑I flagged the risk fails-CLOSED first; ask WHICH WAY a guard fails before assuming.

### Tests and fakes that cannot fail
- 🔴🔥**A PROVISIONING SPEC BREAKS BY SORT ORDER**: NC expires password confirmation 30 min after login, so a `beforeAll` that creates accounts 403s purely for running late → [pw-confirm-sort-order](reference_password-confirmation-expires-so-a-provisioning-spec-breaks-by-sort-order.md). 🔑provision over BASIC AUTH with an explicit header.
- 🔴🔥**A MOCKED DATABASE HID A REQUIRED COLUMN: launchpad's import NEVER landed a dashboard, and reported each failed insert as "skipped"** → [mocked-db-column](reference_a-mocked-database-hides-a-required-column.md). 🔑CI ran PHPUnit in STUB mode, so the one real-DB test SKIPPED there; read the skip count, not "OK".
- 🔴🔥**OPCACHE MADE TWO MUTATION CHECKS READ GREEN**: the container still served the unbroken code → [opcache-mutation](reference_opcache-makes-a-mutation-check-read-green.md). 🔑`validate_timestamps=1`,`revalidate_freq=0` BEFORE trusting a mutation.
- 🔴🔥**A GUARD TEST IS NOT DONE UNTIL YOU HAVE WATCHED IT FAIL** → [mutation-check](reference_a-guard-test-must-be-mutation-checked.md). 🔑break the invariant, confirm the RIGHT assertion reddens, restore, diff vs backup; a test can pass locally because an optional app is ABSENT and die in CI where it is present.

### Blast radius and references
- 🔴🔥**A SLUG RENAME HAS NINE HIDING PLACES** → [nine-places](reference_renaming-a-schema-slug-has-nine-hiding-places.md). 🔑grep case-insensitively; slugs ≤36 chars; `ci-seed.sh` exits BEFORE playwright so a miss reports every spec NOT RUN.
- 🔴🔥**A NAME MATCH BETWEEN SCHEMAS IS NOT A DUPLICATE**: I over-claimed a dossiq audit TWICE; comparing COLUMNS to PROPERTIES rejected 8 of 11 clusters → [name-is-not-a-duplicate](reference_a-name-match-between-schemas-is-not-a-duplicate.md). 🔑publish a confidence grade per row, never a total.
- 🔴🔥**A LIVE SCHEMA ROW IS NOT A CLAIM**: live rows said 24 collisions, declared-vs-declared says 18 → [row-not-a-claim](reference_a-live-schema-row-is-not-a-claim.md).
- ⚠️**NO FLEET APP DECLARES AN `<app>` DEPENDENCY** in `info.xml`, yet all need openregister at runtime: the App Store will install one alone and it finds no register.

### Gates and process
- 🔴🔥**ARCHIVING AN OPENSPEC CHANGE BREAKS EVERY `@e2e` CITATION THAT NAMES IT**: dossiq #2057 left 119 citations resolving to nothing, and a later `git merge` put my edits INTO the archive → [archive-breaks-citations](reference_archiving-an-openspec-change-breaks-every-e2e-citation.md). 🔑canonical spec if the anchor is there, archive otherwise.
- 🔴🔥**AN EXCLUSION OUTLIVES THE CODE IT CITES**: 26 of 39 name a `*Test` whose impl is ALSO absent — but dossiq's 7 were REMOVED by a migration, not unbuilt → [exclusion-outlives-code](reference_an-exclusion-can-hide-a-feature-that-was-never-built.md). 🔑`git log --all -- <path>` BEFORE saying 'never built'.
- 🔴🔥**WHEN EVERY BRANCH RUN IS CANCELLED, DISPATCH ONE**: `gh workflow run code-quality.yml --ref development` has its OWN lane, so it completes where a push run never does → [tests-hub](hub_tests-that-cannot-fail.md). 🔑I merged dossiq#2322 on a CANCELLED e2e and it had broken 3 tests; re-dispatch on the CURRENT head, a dispatch pins its sha.
- 🔴🔥**`cancel-in-progress:false` DOES NOT STOP PUSH RUNS BEING CANCELLED**: GitHub keeps ONE pending run per group, so 14 of dossiq's last 20 `development` pushes never started → [pending-run-cancel](reference_a-concurrency-queue-holds-one-pending-run-so-pushes-still-cancel.md). 🔑the tell is a run with ZERO jobs.

### Environment and ops
- 🔴🔥**BUT ABORTING ON A *MID-BOOT* FAILURE REDDENS A GREEN SUITE** (6/6 humaniq legs): refuse a BARE tree, WARN on an installed one that dies part-way → [midboot](reference_aborting-a-test-bootstrap-on-a-mid-boot-failure-reddens-a-green-suite.md).
- 🔴🔥**A WSL REBOOT WIPED /tmp AND FOUR AGENTS' UNPUSHED WORK** → [tmp-wiped](reference_a-wsl-reboot-wiped-tmp-and-four-agents-unpushed-work.md). 🔑work in `~/memcap-work`, push right after commit; NEVER run psalm/phpmd/phpunit in 4 agents at once.
- 🔴🔥**OTHER SESSIONS FLIP :8080 INTO MAINTENANCE MID-RUN** (5× in one 8.6min run) → [shared-instance-cycled](reference_the-shared-dev-instance-is-cycled-by-other-sessions.md). 🔑read `status.php` BEFORE+AFTER.
- 🔴🔥**`occ` HAS NO SESSION: EVERY `ObjectService` CALL RUNS AS *Anonymous*** → [occ-anonymous](reference_occ-runs-as-anonymous-so-every-objectservice-call-needs-flags.md). 🔑`_rbac:false,_multitenancy:false`.
- 🔴🔥**`occ upgrade` RE-FETCHES THE APP FROM THE APP STORE, AND THE RELEASED PACKAGE SHIPS NO `src/`** → [upgrade-refetch](reference_occ-upgrade-refetches-the-app-and-deletes-src.md). 🔑`appstoreenabled=false`.
- 🔴**`gh` IS A SNAP AND CANNOT READ THE SCRATCHPAD** → [gh-snap-path](reference_gh-is-a-snap-and-cannot-read-the-scratchpad.md), and a scratchpad `pr.md` is NOT private: one was overwritten with ANOTHER change's PR body → [pr-body-collision](reference_agents-share-a-scratchpad-so-a-pr-body-can-be-published-from-another-agents-file.md). 🔑author+publish in ONE heredoc.

### Programmes and projects
- project_wbso-uren-toolkit.md: 🚧 WBSO uren; option id needs a YEAR; 🔑reconcile REFUSES a window ≠ the rebuild's.
- [fleet-web-analytics](project_fleet-web-analytics-programme.md): 🚧 tracking-as-a-service on portaliq · [pipelinq-marketing](project_pipelinq-marketing-programme.md): 🚧 marketing suite, 20 intake decisions 09-04.
- [fleet-promotion-runbook](project_fleet-promotion-runbook-2026-08-30.md): 🚧 dev→beta→main; 10 started, 11 wait on certs. **Promotion IS the alert fix.**
- [project_fleet-iq-renaming.md](project_fleet-iq-renaming.md): 🚧 iq rename; **Planninq** (NOT Planiq: Anaplan PlanIQ™). The app id moves PER APP: `<id>` in `appinfo/info.xml` is the only authority.
- 🔴 `development` is advisory EXCEPT nextcloud-vue, which is gated, so every merge there needs `--admin` → [ncvue-ruleset](reference_nextcloud-vue-development-has-a-real-ruleset-and-an-admin-bypass.md) · [org-rulesets](project_org-rulesets.md). Others: [hermiq-review](project_hermiq-review-2026-09-06.md) · [store-over-federated](project_store-over-federated-config.md) · [launchpad-single-surface](project_launchpad-is-the-fleets-only-single-surface-app.md).
