---
name: evergreen-refs
description: "Stable technical reference facts: commands, APIs, versions and how-tos that stay true"
metadata:
  node_type: hub
  type: reference
  originSessionId: 60020fbd-1857-414e-a0ef-142f80c269a8
  modified: 2026-08-16T09:20:15.054Z
  visibility: public
---

**Belongs here:** a fact you will look up again that is not a trap or incident.
**Not here:** traps and incidents → the topic hub they are about

Moved out of MEMORY.md to keep the index small. Every entry here is still live.

- 🔴🔥🔥🔥 **A GATE THAT READS PROSE CAN BE SWITCHED OFF BY APOLOGISING TO IT** → [prose-switches-gates-off](reference_a-gate-that-reads-prose-can-be-switched-off-by-apologising.md) — **47 of 65 gates**; the comment that switches a gate off is the one that ADMITS THE DEBT. ⚠️ **count PROBE HITS**, enumerators are not uniform.
- 🔴🔥🔥🔥 **Verification instruments that TRUNCATE** → [truncating-instruments](reference_verification-instruments-that-truncate.md) — **`/check-runs` PAGES AT 30**; my "all green" hid a HIGH CodeQL failure. ✅ `?per_page=100`, read `total_count`. ⚠️ `cancelled` ≠ failure ≠ verdict.
- 🔴🔥🔥🔥 **Git shapes that lie** → [submodule-core-worktree](reference_submodule-worktrees-inherit-core-worktree.md) · [reformat-merge](reference_merging-branches-across-a-wholesale-reformat.md). ⚠️ **a verdict IDENTICAL for all N candidates is not a test.**
- 🔑🔥🔥🔥 **OpenRegister / Hydra architecture** → [or-gotchas.md](or-gotchas.md) — **HYDRA HAS NO DATABASE, the REPO is the record** · **`<install>` is the ONLY unconditional repair hook**. 🔴 **18 tests red because their DOUBLES pinned a signature that moved** → [doubles-pinned](reference_test-doubles-pinned-to-a-signature-that-moved.md) — **a stale mock REPORTED A SECURITY HOLE THAT DOESN'T EXIST**; **LOCAL vs CI are different LAYERS**. 🔑 **"hydra WORKS" ≠ "hydra BUILDS"** → [builder-blocker](reference_hydra-builder-what-exists-and-the-one-blocker.md) — the agent has **no shell/fs/checkout**.
- 🔴🔥🔥🔥 **A branch that fires EMPTY erases another branch's items** → [empty-firing-erases](reference_or-flow-empty-firing-erases-a-shared-place.md) — `advanceItems()` **ASSIGNS** even when nothing was produced. 🔴 **`onError` inside `config` is NO policy.** ⚠️ **MERGED ≠ DEPLOYED.** 🔴 **FOUR flow traps log `completed / in 1 / out 1` while doing NOTHING** → [flow-node-traps](reference_or-flow-node-traps-that-report-completed.md). 🔴 [CI/CD vs Nextcloud's](reference_conduction-vs-nextcloud-cicd.md) — **the wrong PHP formatter documented.**
- ⚠️🔥🔥🔥 **[patterns.md](patterns.md)** — one `extends` on an absent app's class **500s EVERY route** · `docker ps -qf name=` is a **SUBSTRING** match · `flow_runs.flow_id` is a **UUID** · **an exemption's reason is a TESTABLE CLAIM**.
- ⚠️🔥🔥🔥 **Reading CI** → [quality-tooling.md](quality-tooling.md) — an unparseable shared workflow fails EVERY repo · **`gh run view --job --log` returns 0 bytes, exits 0** (use the **jobs API**) · a **403** parsed as empty success. 🔑 **print `jobs | length`, the job's OWN conclusion, and the STATUS CODE.**
- ⚠️🔥🔥 [nc-vue's `vue3` line is branch `feat/vue-3`](reference_ncvue-vue3-lineage-and-new-component-gates.md) — the beta line ships to NOBODY. 🔴 **that branch was DELETED after nc-vue#637** (last publish `2.2.0-vue3.19`) while `.releaserc.json` still names it as the vue3 channel — **restore it before cutting another `-vue3.N`**.
- 🔥🔥 **OR data-layer** → [or-gotchas.md](or-gotchas.md) — metadata filters **NESTED under `@self`** · `saveObject` is **PUT-semantic** · `deleteObject` is **SOFT** · PHP `foreach (… ?? [] as &$e)` **silently discards every write** · `$ref` slug resolution is **INSTANCE-GLOBAL**.
- 🔴🔥🔥🔥 **An `add_header` in a nested nginx `location` DISCARDS every inherited one** → [nginx-add-header](reference_nginx-add-header-replaces-inherited.md). Security headers were on `/` and **absent from every .js/.css** — the one place `nosniff` matters. ⚠️ `expires` + `add_header Cache-Control` emits **TWO contradictory headers**. 🔑 **an uncached `index.html` ships STALE bundles after every deploy** — it nearly made me call a correct fix broken; **prove which bytes the browser ran**. ⚠️ a node list captured **before** a React re-render reports **DETACHED** nodes.
- 🔧 env-bricking → [OCP stubs](reference_ocp-stubs-autoloaded-brick-the-instance.md) · [sabre/xml](reference_or-vendor-sabre-shadows-core-caldav.md). 🔥🔥 Frontend/Vue → [webpack-vue.md](webpack-vue.md) — nc-vue v9 prop is `modelValue` · gridstack DUAL-PACKAGE = 0px · published nc-vue dist CRASHES. 🔥🔥 app e2e → [patterns.md](patterns.md) — **parallel browser agents on ONE instance fabricate defects** · `page.once('dialog')` **never fires** once a native dialog becomes a component · `networkidle` **hides** the race.

## Moved from MEMORY.md 2026-08-16 (index was 21.4KB against a 17.1KB target)

### Reading CI and gates
- 🔴🔥🔥🔥 **AN E2E SUITE CAN BE MEASURING AN UNBUILT OR UN-ONBOARDED APP** → [e2e-unbuilt-unonboarded](reference_e2e-measured-against-an-unbuilt-unonboarded-app.md): same 53 specs gave 23/181, then 160/77, then a real verdict. **`/js/` is gitignored so the checkout looks clean**; **Docker Desktop on WSL silently empties a bind mount** (`docker inspect` still lists it — `docker exec ls` the mountpoint; a restart fixes it, then `occ upgrade` for the 503). 🔑 probe `#<appid>` root + open `<dialog>`s BEFORE believing any e2e number. ⚠️ **a truncated run reports a FLOOR**, and two truncated runs are not comparable.
- 🔴🔥🔥 **TWO GENERATORS FOR ONE TRACKED FILE DISAGREE ON *SHAPE*, NOT COUNT** → [two-generators-one-file](reference_two-generators-one-tracked-file.md): object-vs-array meant the loser's `--check` could NEVER pass. **The SPEC was the wrong thing.** Fleet rule: generate at COMMIT time via `.githooks/pre-commit`, CI verifies READ-ONLY.
- ⚠️🔥 **`gh api repos/X/contents/<f>` READS THE DEFAULT BRANCH** — `?ref=development` or a fleet sweep reports zeros for every app whose release PR has not run.
- 🔴🔥🔥 **`gh pr checks` REPORTS A CANCELLED JOB AS `fail`** — a superseded run showed **35 "failures"**. **Read the run's `conclusion` first.**
- 🔴🔥🔥🔥 **THE GATE SUITE CHANGES UNDER YOU — gates come from `.github@main`.** hermiq: 9 failed vs dev's 9, same COUNT different CONTENT; the tell was the **highest gate number**. 🔑 **RERUN THE BASE for the SAME suite before judging.** (Seen again 2026-08-16 on scholiq#338: head ran gate-84, base ran gate-16/61 — the diff invented one "new" failure and two "fixes".)
- 🔴🔥🔥 **`/apps/<app>/l10n/<lang>.js` RETURNS 200 SERVING THE SPA SHELL** — `res.ok` passes on HTML. Resolve via **`OC.appswebroots`**; assert the body starts `OC.L10N.register`.
- 🔴🔥🔥🔥 **INSTRUMENTS TRUNCATE AND STILL EXIT 0** → [instruments-that-truncate](reference_verification-instruments-that-truncate.md): `/check-runs` and `/jobs` **PAGE AT 30** — **`?per_page=100`, always**. 🔴 a rollup showed 5/5 GREEN while the suite FAILED (they attach to the **MERGE sha**); **a tiny check count is the tell.**
- 🔴🔥🔥🔥 **A GATE THAT READS PROSE CAN BE SWITCHED OFF BY APOLOGISING TO IT** (47 of 65). ⚠️ only 3 gates honour `[hydra-gate-<name> exclude]` — **gate-7 does NOT**; CI runs gates **full-repo**, so a base finding reddens every PR.
- 🔴🔥🔥 **A GATE GUARDED WITH NO `else` EMITS NOTHING, AND A SILENCE IS A PASS** → [gate-emits-nothing](reference_a-gate-that-emits-nothing-is-not-a-gate.md). 🔑 **replay a new gate against the commit it was written for.** · **`enable-playwright` DEFAULTS TO FALSE — shillinq's 39 specs had NEVER run** while its column read `skipped`: **check the SWITCH, not the result.**
- 🔴🔥🔥🔥 **NPM 10 CANNOT `npm ci` AN NPM-11 LOCK** → [npm11-migration](reference_npm11-migration-and-workflow-resolution-traps.md): **Node 22 bundles npm 10, Node 24 npm 11**; `gh run rerun` does NOT re-resolve `uses:…@main`. ⚠️ `gh pr checks`=GraphQL vs `gh api`=REST, **separate quotas**. · 2FA: [npm-web-otp](reference_npm-unpublish-web-otp-without-authenticator.md).
- ✅🔥🔥🔥 **nc-vue: the `vue3` line was FOLDED INTO 2.3.** `latest` = **`2.3.0`**, a real Vue 3 build. ⚠️ the old "`latest` is Vue 2" warning is OBSOLETE. ✅ all 19 apps on `^2.3.0`.

### Behaviour that looks like a pass
- [One flow system, two stores](reference_one-flow-system-two-stores.md) — the Flow ENTITY runs; the agentflow OBJECT mirror drifts silently. Bind by UUID.
- [Playwright skips are invisible passes](reference_playwright-skips-are-invisible-passes.md) — **same SHA ran BOTH ways (183/0 and 181/2); the SKIP COUNT separates flake from regression**.
- 🔴🔥🔥 [A bypassed lazy-loader renders an HONEST-SOUNDING empty state](reference_lazy-loader-bypassed-renders-honest-empty-state.md) — "No flows exist yet" is also what an UNLOADED list says.
- 🔥🔥 [gate-1 spdx-headers checks PRESENCE, gate-28 checks the VALUE](reference_spdx-gate-checks-presence-not-value.md) — 6 files passed gate-1 declaring AGPL-3.0 in a EUPL-1.2 app.
- 🔴🔥🔥🔥 [AN ANNOTATION-ONLY SCHEMA CHANGE NEVER DEPLOYS](reference_annotation-only-schema-change-never-deploys.md) — deployed version ≥ declared ⇒ import SKIPS, and `schemaContentDiffers()` compares only **properties/required/authorization**, never `configuration`. openbuild `exportJob` declared 0.1.0 vs deployed **1.0.0** ⇒ **every export stuck at `queued`, zero log lines**. ⚠️ OR list API needs `_limit`; `limit=5` is a PROPERTY FILTER returning `total: 0`.
- 🔴🔥🔥🔥 [e2e background jobs + NcSelect](reference_e2e-background-jobs-and-ncselect.md) — **`cron.php` runs ONE job per web call and a re-queuing broken job STARVES yours** → `occ background-job:worker --once '<Class>'`. **A loading flag hides the empty-state hint AND disables the control.** `Escape` closes the vue-select dropdown, not the modal. 🔑 **a helper that cannot fail must still SAY WHAT IT DID.**

### Dev environment
- 🔥 [forge `base_tree` OVERWRITES](reference_brokered-forge-path-traps.md) · [dep bump no build](reference_dependency-bump-no-build-exercises.md) · [clone-wave vendor SYMLINK](reference_isolated-clone-build-wave-vendor-symlink-hazard.md) · [topology](reference_dev-container-topology.md) 8080 admin:admin · [browser pool](reference_wsl-memory-budget-browser-pool.md).
- 🔥🔥 [PHPUnit in a WORKTREE needs a COPIED `vendor/`](reference_run-phpunit-in-a-worktree-copy-vendor.md) (never symlink; ⚠️ may LACK `conduction/hydra-gates`) · `gh` is a confined snap (no `/tmp/claude-*`) · **WSL Docker = separate VHDX** ([cleanup](reference_wsl-disk-cleanup-levers-2026-07.md)) · NC password min 10 chars · **no xdebug/pcov in the container** (so coverage cannot be reproduced locally).
- 🔴🔥🔥🔥 **MUTATION TESTING THROUGH A BIND MOUNT SHIPPED THE MUTATION; THE CONTAINER-LOCAL COPY LOADED THE ORIGINAL CLASS AND REPORTED GREEN** → [bind-mount](reference_mutation-test-through-a-bind-mount-shipped.md) · [copy-loads-original](reference_mutation-copy-loads-the-original-class.md). 🔑 **`ReflectionClass::getFileName()` first.**
- ⚠️🔥🔥 **`occ maintenance:repair --include-expensive` OUTLIVES A KILLED `docker exec`** (2026-08-16). `timeout` killed the CLIENT; the php process kept running in the container, load hit **60**, root went 0.75s → 31s and the dashboard timed out. It had also set **maintenance mode**, so the instance served **503** until `occ maintenance:mode --off`. 🔑 **killing `docker exec` does not kill what it started — check `ps` INSIDE the container**; a half-killed repair is worse than a slow one, so let it finish.



## Index detail moved out of MEMORY.md (2026-08-17)

- 🔴**A WORKFLOW THAT NEVER STARTED IS ABSENT, NOT FAILING** → [never-started](reference_a-workflow-that-never-started-is-not-a-failing-job.md) (dup YAML keys ⇒ **jobs = 0**, run titled by PATH). 🔴 **THEN TWO PRs DELETED THE KEY FROM BOTH SIDES** → [both-sides](reference_two-prs-deleted-the-same-key-from-both-sides.md) ⇒ **jobs=41, all green, E2E `skipped` — quieter than the outage.**
- 🔴**A STALE BASELINE INVENTS A REGRESSION; A STALE CONTAINER OR BUNDLE INVALIDATES EVERY e2e NUMBER.** ⚠️ **`js/` is gitignored — md5 the BUILT artefact against what the container serves** · **the moved base may be in ANOTHER REPO** · **a stale branch has the SAME CI signature as a regression — only the FILE LIST separates them.**
- **HYDRA HAS NO DATABASE, the REPO is the record** · **`<install>` is the ONLY unconditional repair hook** → [or-gotchas](or-gotchas.md). ⚠️ **app version unchanged ⇒ `occ upgrade` is a no-op.** 🔴 **a stale mock REPORTED A SECURITY HOLE THAT DOESN'T EXIST** → [doubles-pinned](reference_test-doubles-pinned-to-a-signature-that-moved.md) — check a corrected double against the LIVE class's `getConstructor()`.
- 🔴**THE GATE SUITE CHANGES UNDER YOU — gates come from `.github@main`.** **Every vendored copy is stale, and so is a local `.github` checkout.** · **A GATE THAT READS PROSE CAN BE SWITCHED OFF BY APOLOGISING TO IT.** · **`enable-playwright` DEFAULTS TO FALSE.**
- ✅**nc-vue: `latest` = `2.3.0`**, all 19 apps on `^2.3.0`. 🔴 **NPM 10 CANNOT `npm ci` AN NPM-11 LOCK.** 🔴 **`CnDetailPage` gates on the OBJECT but reads the SCHEMA once — if the schema lands second the guard LATCHES FOREVER** (fleet-wide, `beta`+`main`). 🔴 **the store keeps ONE collection slot per type** ⇒ a chair saw an empty agenda, a non-chair saw it correctly.


## Moved from the index

Relocated from MEMORY.md 2026-08-20 to keep the index under its read limit. Same claims, same links.

- 🔴**A MAPPED SYNC NEVER SKIPS; EVERY UPDATE MINTS A CONTRACT** → [sync-defects](reference_mapped-syncs-never-skip-and-updates-mint-contracts.md).
- 🔴**AN ADDITIVE KEY DIES AT EVERY STEP THAT *REBUILDS*** → [rebuild-step](reference_an-additive-key-dies-at-every-rebuild-step.md).
- 🔴**AN UNDECLARED FIELD IS INVISIBLE** → [undeclared](reference_an-undeclared-field-is-invisible.md). 🔑**count the "unknown" bucket.**
- 🔴**A WORKFLOW THAT NEVER STARTED IS ABSENT, NOT FAILING** → [never-started](reference_a-workflow-that-never-started-is-not-a-failing-job.md).
- 🔴🔥**FIND WHAT *BINDS* A HOSTNAME BEFORE THEORISING DNS** → [verified-not-pointed](reference_a-verified-custom-domain-is-not-a-pointed-one.md) · **THREE sites, THREE repos** → [www-vs-docs](reference_conduction-doc-sites-www-vs-docs.md).
- 🔴**A FILTER ON A NON-PROPERTY MATCHES NOTHING** → [filter-on-a-non-property](reference_a-filter-on-a-non-property-matches-nothing.md). **`find($uuid)` THROWS on a miss** · **A STALE BASELINE INVENTS A REGRESSION.**
- 🔴**AN ANNOTATION-ONLY SCHEMA CHANGE NEVER DEPLOYS** → [annotation-only](reference_annotation-only-schema-change-never-deploys.md). ⚠️**OR list needs `_limit`** · 🔴**OWNER LOOKUP RUNS AS `Anonymous`** → [owner-lookup-anon](reference_owner-lookup-runs-as-anonymous.md) · **A PHPUnit MOCK CANNOT OBSERVE NAMED ARGUMENTS.**

- 🔴**`find` HERE IS `bfs` AND REJECTS `-newermt`** → [find-is-bfs](reference_find-is-bfs-newermt-silently-empty.md).
- 🔴**`opcache_reset()` via CLI IS A NO-OP; web opcache revalidates every 60s** → [opcache-noop](reference_opcache-cli-reset-is-a-noop.md).
- 🔴**MUTATION TESTING THROUGH A BIND MOUNT SHIPPED THE MUTATION** → [bind-mount](reference_mutation-test-through-a-bind-mount-shipped.md).

## Index detail moved out of MEMORY.md (2026-08-20)

Trimmed to keep the index under its read limit. Nothing here is retired — these are
the long forms of index lines that now carry only their headline.

### Local and CI checked different interfaces (build/boot)

`tests/bootstrap-unit.php` registers a HAND-MAINTAINED
`tests/stubs/OpenRegister/Contract/ObjectServiceInterface.php` as the OpenRegister
namespace; CI loads the REAL one from a deployed tree. When a contract method was
added upstream (`patchObject()`, hydra-gates v1.8.1) every test double became
abstract, so **all 6 PHPUnit legs went FATAL while local ran 4657 green**.

- **ALL legs failing identically = an environment/contract difference, NOT flake.**
- When a contract shifts, grep for EVERY double — including ones added after the
  announcement — and update the local stub too.

This is the same family as
[[verify-a-contract-against-the-tree-the-app-resolves]]: know which tree supplies
the contract before you trust what it says.

### A `*/` inside docblock prose truncates the file for a comment-stripping scanner

A gate fixture documented `authorize*/require*/ensure*`; that `*/` closed the
docblock early, so the method under test VANISHED from the scanner's input and the
fixture "passed" by never being read.

**A control that passes must be shown to FAIL when reverted** — that revert is what
exposed it.

### Fleet gate-drift routine — the Friday routine has never run

drift-sweep 1 run/**failed**, cve-release 1 run/**failed**, friday-merge **0 runs** —
all on the missing org secret `FLEET_DISPATCH_TOKEN`. The design is right (gates
resolve at run time, so a gate change reddens apps with no commit).

- **`schedule:` CANNOT CHOOSE A BRANCH** — cron uses the DEFAULT branch, and 9 of 18
  repos default to `main`. Only `workflow_dispatch` takes a ref.
- Verify it DISPATCHED, not that the job went green.

### A head sha carries runs from multiple events

I read the Sync-to-Beta PR run as the development verdict and called the fleet
"8 of 18 red" (actual: 13 green / 4 red). **Filter `event=="push"` BEFORE
`sort_by(.run_number)|last`.**

Push NO LONGER sets `origin/beta` (the workflow changed) — `origin/beta` now means a
PR TARGETING beta. Confirm a memory's mechanism still exists before asserting it.

### `gh` turns absence into success — including in my own code

`--log-failed` returns 0 bytes and exit 0; `?per_page=100` truncates;
`/runs/<id>/jobs` returns the LATEST attempt only.

The same pattern in my own helper: returning `""` for both failure AND
success-with-no-output made `git cat-file -e` (silent on success) read as "absent",
so a tracked file looked untracked and diff-scoping silently checked EVERYTHING.
**Read a silent-success probe by EXIT STATUS.**

### `readOnly:true` has no backend bypass

Marking a lifecycle `status` readOnly BREAKS EVERY TRANSITION — `TransitionEngine`
writes through the same `saveObject()`.

- Safe only for immutable-after-create fields (`uuid`, `tenant_id`).
- NOT enforced on CREATE, and unchanged values never violate it.
- `x-openregister-readonly-when` is CLIENT-ONLY (0 PHP references).
- Fleet 2026-08-20: 459 machine-owned fields editable vs 12 readOnly.
- `CnObjectDataWidget.editable` defaults TRUE.

### nc-vue / npm / node version coupling

Shared `release.yml` still defaults node **22** while `quality.yml` moved to **24** —
portaliq/launchpad Releases were ALL-RED forever while Code Quality stayed green.
Pass `node-version: "24"` in the app's caller.

**RUN THE CONTROL ON THE BRANCH THAT BUILDS (`beta`), not the one you are on** — my
branch's lock passed on BOTH npm majors. A comment asserting parity is not parity.

### Fleet page types (2026-08-20)

1,427 pages; 319 are not index/detail/dashboard; 58 of those already render a typed
component inside a `custom` shell (~29,700 LOC). openregister = 36 custom, ZERO
typed. Gate-69 proposed in .github#524. **Public booking portals belong in
portaliq** (user, 2026-08-20).

### Routable is not reachable (Learniq nav)

ADR-044 §5 allows relocated / carded / kept-in-nav — "its route still resolves" is
NOT one of them. **Name the surviving surface for every `removals` id.**

- Local `check:manifest` validates only the BASE manifest.
- A gate failing a legitimate pattern may be a STALE PIN.
- A menu item may carry BOTH a route and children.

### I eliminated 12 hypotheses for a bug that didn't exist

All 5 "broken" shillinq pages render. **REPRODUCE THE SYMPTOM BEFORE HYPOTHESISING A
CAUSE.**

- 4 INVERSIONS = the subject/control split is WRONG.
- A hash deep link in a HISTORY-mode app silently falls back to the default page and
  looks exactly like "renders nothing".

## Index detail moved out of MEMORY.md (2026-08-21)

Trimmed to keep the index under its read limit. Headlines stay in the index; the
long forms live here.

### Silent feature loss / dead declarations (2026-08-21)

- **A CONFIG KEY NO COMPONENT READS IS A COMMENT** → [[a-config-key-no-component-reads-is-a-comment]].
  31 related-object lists across 20 fragments rendered NOTHING: the key was
  `relatedLists`, the prop is `relatedCollections`, so it landed in `$attrs` —
  rendering nothing and erroring nothing.
  - Root enabler: `src/manifest.d/*.json` was **UNVALIDATED ENTIRELY** (the shell
    generator drops `config`).
  - ⚠️ `@self.id` IS NOT A TOKEN — unresolved tokens make the widget SKIP THE QUERY.
  - ⚠️ A schema `example` can be STALE — pick tokens from what the child STORES.
  - ⚠️ A converted-but-wrong filter renders empty while LOOKING fixed.
- **A GENERATED FILE THAT IS ALSO COMMITTED ROTS INVISIBLY** →
  [[a-generated-file-that-is-committed-rots-invisibly]]. Every consumer regenerates
  it first, so the committed copy drifted +77 lines on `development` with nothing red.
  The regeneration that keeps the build correct is what makes the drift invisible.
  - ⚠️ Clean up on `process.on('exit')` — `try/finally` does NOT run after
    `process.exit()`.
  - ⚠️ Land a drift gate LAST.
- **PARITY IS A FAILING *TEST* SET, NOT A FAILING *JOB* SET** →
  [[parity-is-a-failing-test-set-not-a-failing-job-set]]. #993 hit textbook
  job-parity while hiding 2 store-CRUD failures inside an already-red job.
  - A CANCELLED run reports FEWER failures and masquerades as parity — count
    `cancelled` and assert a JOB-COUNT FLOOR.
  - ⚠️ An unexpanded matrix name (`${{ matrix.x }}`) means the matrix never expanded.
  - ⚠️ When the base branch has no completed run, diff against a SIBLING PR.
- **MY OWN LEDGER CARRIED 3 FALSE PREMISES IN ONE NIGHT**: phpcs "cannot run" (it was
  green in CI); ThreeWayMatch "no tests" (landed a day earlier);
  `outstanding_commitments` "matches nothing" (`field`/`ref` name DIFFERENT schemas).
  Verify a ledger entry before acting on it — a local symptom gets promoted into a
  fleet claim with a precedent that never existed.
- **phpcs 4 EXIT CODES ARE A BITMASK**: `1 FIXABLE | 2 NON_FIXABLE | 4 FAILED_TO_FIX |
  16 PROCESS_ERROR | 64 REQUIREMENTS_NOT_MET`. They MOVED in 4.0, so mapping `exit 3`
  to "could not run" relabels real findings as tool noise. Fixed fleet-wide in
  `.github#528`.
- **A PROPERTY RENAME IS A *REFERENCE* MIGRATION TOO**: 11 aggregation refs stranded
  on Dutch names after the English rename; nothing resolves them at import time, so
  each silently returns NOTHING. Grep the aggregations, not just the code.
- **A SKIP AND A PASS ARE INDISTINGUISHABLE IN THE SUMMARY LINE**: an `isVisible()`
  probe (no auto-wait) before rows load self-skipped 3 of 4 runs.
  ⚠️ e2e locators: the instance renders DUTCH, and a label-only locator can match
  ANOTHER feature's element (`getByRole('link',{name:'Scenarios'})` matched
  cashflow-13wk's leaf) — assert on manifest IDs / `data-testid`.

### "58 mis-typed custom pages" was wrong

All 58 carry a `_note` with a real reason (a slot `type:index` has no room for; a
fetch that is not an OR index endpoint). The gate rule would have been a **100% false
positive against the fleet's own documented convention.**

Before writing a rule, check whether the thing you are about to forbid is already
DOCUMENTED — read the `_note`s. A "provably wrong" claim from static shape alone is a
premise, not a finding. Exempt reason-bearing notes the way gate-29 does.

### The box filled to 100% and it crashed Chromium mid-Playwright

113M free of 251G. `Target crashed` / session-closed reads exactly like CPU-load
flake. Culprits: `~/.pdepend` phpmd cache at **4.1GB**, and per-change worktrees with
a COPIED `vendor/` at ~475MB each (16 of them = 7.7GB).

`df -h /` before blaming load for browser crashes. `rm -rf ~/.pdepend` is free
(regenerable). Remove a worktree once its branch is merged — prove it with
`git merge-base --is-ancestor` first.

### readOnly:true on a required property breaks CREATE

nc-vue drops readOnly props from the FORM DIALOG (`schema.js:487`). 116 of 117
scholiq fields were required; e2e caught it (1 failed / 427 passed) and it was
REVERTED. Intersect readOnly with `required` FIRST. ⚠️ The refusal returns HTTP 500,
not its own message (openregister#2649).

### Fleet → beta, 18/18 released 2026-08-20

**A FILE-LEVEL "NOTHING LOST" MERGE CHECK MISSES CONTENT LOST INSIDE RESOLVED FILES**
→ [[a-file-level-merge-check-misses-content-loss]]. Count a disputed SYMBOL on
old/merged/source (18→3→0) — a count BETWEEN the inputs means a half-state.

🔴 `.[0]` IS NOT "LATEST" (2024 drafts sort first) — filter `draft==false` then
`sort_by(.published_at)|last`.

## A NAMED argument passed into a `__call`-dispatched method silently becomes null
`Organisation::setActive()` (openregister) forwarded `parent::setActive(active: $value)` into Nextcloud's `Entity::__call`, whose setter path reads `$args[0]`. **Named arguments arrive keyed by name, so `$args[0]` is undefined and the stored value is `null`.** Measured 2026-09-03: `setActive(true)` → `NULL`, `setActive(false)` → `NULL`; every partner organisation dossiq migrated landed with `active = NULL`. Filed as openregister#3375.

🔑 PHP will not warn you: the call is syntactically valid, the magic method runs, and the write "succeeds". Any magic-dispatch seam (`__call`, `__callStatic`, and NC's `Entity` magic setters in particular) drops named arguments on the floor. Grep call sites for `\w+:\s*\$` wherever magic dispatch is in play.

🔑 A test that asserts *the setter was called* cannot catch this. Assert the **stored value**.

Found by the same sweep that ran dossiq's suite against the REAL OpenRegister instead of its stubs (`DOSSIQ_REAL_FLOW_ENGINE=1`): 50 failures → 11 distinct points of stub/real API drift. One was `FlowNodeResumeState::CONTEXT_KEY` claiming `'resumeState'` (the run-level bag) where the engine says `'resume'` — a key collision that made a wrong constructor *survivable in tests*, because a node handle stored at the run-level key was still found, in a layout the engine never produces. See [[a-fake-that-agrees-with-the-caller-cannot-fail]].

⚠️ Tooling caveat from the same run: a hand-rolled PHP method extractor mis-parsed every class past its first interpolated string, because `"{$a}"` opens with `T_CURLY_OPEN` (an array token) and closes with a plain `}`, so a naive brace counter loses depth. It reported a method absent that was declared on line 2065. Ground-truth any hand-rolled parser against real files before concluding from it.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (64)

- [[specter-postgres-not-sqlite]]: Always query the live Postgres intelligence DB (port 5433, container intelligence-db); the SQLite intelligence.db at the repo root is a stale fallback
- [[a-filter-on-a-non-property-matches-nothing]]: OpenRegister's `findAll(['filters' => ['id' => …]])` addresses JSON properties, so filtering on `id` returns an empty set for every value — and the caller reads that as \"not found\" without logging.
- [[a-gate-that-emits-nothing-is-not-a-gate]]: What the hydra-gates package's own invariants enforce on a NEW gate — and the two ways my first drafts failed them
- [[a-gate-that-reads-prose-can-be-switched-off-by-apologising]]: 2026-08-13 — 47 of 65 Hydra gates could be silenced or falsely triggered by a COMMENT; the sentence that switches a gate off is the sentence admitting the debt
- [[a-verified-custom-domain-is-not-a-pointed-one]]: docs.conduction.nl is a Cloudflare WORKER (Static Assets), not GitHub Pages — every *.conduction.nl docs site is. GitHub Pages reported the domain as its own, verified, while serving nobody. Find what BINDS a hostname before theorising about DNS or cache.
- [[a-workflow-that-never-started-is-not-a-failing-job]]: Two causes of startup_failure — duplicate YAML keys, and a called workflow requesting a permission its caller lacks (validated STATICALLY, before any job `if:`). Both yield zero jobs, no logs, no annotations; docs.conduction.nl silently served a 3-month-old build this way.
- [[an-additive-key-dies-at-every-rebuild-step]]: A new descriptor key must be forwarded at EVERY step that rebuilds the descriptor from a fixed key list — four correct steps were beaten by one un-named copy
- [[an-undeclared-field-is-invisible]]: A metadata field that a consumer refuses to infer produces no error when omitted — 87 of 177 tools declared no subject/action and nothing failed
- [[annotation-only-schema-change-never-deploys]]: A schema change that only adds an x-openregister-* annotation silently never deploys when the deployed version is >= the declared one — schemaContentDiffers() ignores configuration
- [[app-health-page-is-the-fleet-list-of-record]]: docs.conduction.nl/hydra/operations/app-health is the SINGLE SOURCE OF TRUTH for which apps exist, which are deprecated, and which are being renamed. Source lives at ConductionNL/.github docs/hydra/operations/app-health.md. Never rebuild the fleet list from memory or from CLAUDE.md.
- [[brokered-forge-path-traps]]: Landing commits through the OpenRegister credential broker instead of git push — what it can do, the two traps that bit, and the PAT/token facts
- [[compliance-engine-playbook]]: Reusable methodology for building a compliance rule-engine in any fleet app; kickoff goals written for hrmq + scholiq
- [[conduction-doc-sites-www-vs-docs]]: Conduction runs THREE separate doc/web sites in three different repos — www.conduction.nl is conduction-website, docs.conduction.nl is ConductionNL/.github (docs/ + website/), and handbook is MkDocs. Guessing which one costs a wrong-repo merge.
- [[conduction-roadmap]]: Central roadmap for Conduction-wide and app-wide future features lives at .github/docs/ROADMAP.md
- [[conduction-vs-nextcloud-cicd]]: Where the Conduction fleet's CI/CD collides with Nextcloud's own app CI/CD — 4 spaces vs tabs, cs:check aliasing, ocp pinned below info.xml — and the measured config drift across all 18 core apps.
- [[credential-appside-injection]]: App-side credential injection — how OpenConnector Sources (and any app) store a Doriath credentialRef instead of a secret for ARBITRARY/self-hosted hosts the immutable broker catalogue can't host-lock
- [[dependency-bump-no-build-exercises]]: hydra's nextcloud-test image was unbuildable for two months — a PHP 8.5 bump broke the NC install, hidden because every build pulled the pre-bump PUBLISHED image instead of rebuilding
- [[dev-container-topology]]: The running nextcloud dev container belongs to compose project `openregister`, not the .github compose file; how to find the real config and DB
- [[docudesk-anonymization-ner-backing]]: How DocuDesk's anonymization/PII feature is backed and which view to use to demo it populated
- [[dossiq-admin-settings-sections-map-to-the-apps-that-already-own-the-data]]: Where dossiq's admin-board settings really live, so no second store is created: integriq owns connections and DSO activity mapping, shillinq owns leges, OpenRegister owns the working calendar, thematiq/Nextcloud theming own Huisstijl, portaliq owns portal intro and CORS.
- [[duo-rod-po-wants-a-bsn-and-its-xsd-is-not-public]]: DUO ROD-PO needs the pupil's BSN or onderwijsnummer (not the ECK iD), its message XSD/WSDL is only sent to registered suppliers via helpdeskpo@duo.nl, and learniq's adapter still deviates from the PvE
- [[e2e-background-jobs-and-ncselect]]: Driving a Nextcloud background job from Playwright, and the three ways an NcSelect defeats a test — from six CI iterations on openbuild#206
- [[e2e-measured-against-an-unbuilt-unonboarded-app]]: A Playwright suite can fail en masse for two environment reasons that look exactly like broken application code — no `js/` build in the mounted checkout, and an app that has never completed its own first-run setup.
- [[feature-page-commercial-overlay]]: Docs /features pages are driven by a curated features.overlay.json (preset 3.26.0); honest stable/beta/soon + NL/EN + OpenRegister providedBy provenance
- [[filter-var-boolean-null-on-failure-returns-false-for-null]]: PHP filter_var(null or '', FILTER_VALIDATE_BOOLEAN, FILTER_NULL_ON_FAILURE) returns false, not null, so a missing boolean parameter reads as an explicit no
- [[find-is-bfs-newermt-silently-empty]]: `find` on this box is bfs, which REJECTS -newermt: the error goes to stderr, stdout is empty, and an idle-detection test built on it flagged 365 of 365 session dirs — including the live one — as safe to delete
- [[fleet-docs-branch-quirks]]: Per-repo branch and path quirks for the 18-property docs fleet rollout. Catches that bite every sweep until you remember them.
- [[go-runs-in-the-golang-image-because-the-host-has-no-go]]: This box has no Go; keepiq's cli/, sdk/go and integrations were tested in the golang:1.22 image, with GOTOOLCHAIN=go1.25.13 for Go 1.25, and a module cache inside the clone broke prettier.
- [[hermiq-standalone-phpunit-ocp-autoload]]: Making a Conduction NC app's PHPUnit suite run standalone (CI) — OCP autoload + OC stubs
- [[hydra-builder-what-exists-and-the-one-blocker]]: hydra's build stage: the brokered tree->commit->branch->PR path is PROVEN (four 201s), the author agent cannot read the repo it writes into, and the ONE missing piece is a way to inject a credential into a stage command — which is an ADR decision, not a config tweak.
- [[isolated-clone-build-wave-vendor-symlink-hazard]]: Recipe for running sequential sonnet build agents in isolated clones — vendor symlink trap, container test commands, and why builds must serialize on routes.php
- [[lazy-loader-bypassed-renders-honest-empty-state]]: A picker whose lazy-load handler is bypassed by the only entry point renders \"nothing exists yet\" — indistinguishable from a genuinely empty instance
- [[main-specs-must-not-carry-openspec-delta-headers-and-the-check-ignores-case]]: openspec validate rejects ADDED/MODIFIED/REMOVED/RENAMED Requirements headers in openspec/specs main specs case-insensitively; hydra#712 cleaned seven repos and added a guard test
- [[nc-basic-auth-password-costs-600ms-bcrypt-per-request]]: Benchmarking Nextcloud with Basic auth + the ACCOUNT PASSWORD adds ~600ms of bcrypt per request; use an app token or you measure hashing and blame the app
- [[ncvue-vue3-lineage-and-new-component-gates]]: nc-vue's vue3 line is branch feat/vue-3 (NOT a vue3 branch, NOT beta) — plus the four gates a NEW Cn* component must clear before CI goes green
- [[npm-unpublish-web-otp-without-authenticator]]: How to run npm's 2FA-gated operations (unpublish, dist-tag rm) with a passkey and NO authenticator app — the three flags that all have to be right
- [[npm11-migration-and-workflow-resolution-traps]]: Moving the fleet to npm 11 — why npm 10 cannot install an npm-11 lock, why re-running a workflow does not pick up a merged shared workflow, and where app-level workflows hide
- [[one-flow-system-two-stores]]: OpenRegister's Flow ENTITY is what the engine executes; the hermiq agentflow OBJECT store mirrors it and drifts silently — plus the Flow entity has no slug
- [[opcache-cli-reset-is-a-noop]]: docker exec php -r 'opcache_reset()' is a complete no-op for the web SAPI on :8080 — opcache.enable_cli is Off; the web opcache revalidates on mtime every 60s
- [[openbuild-ci-gates-and-phpunit-83]]: openbuild Forgejo CI gates, how to run phpunit on PHP 8.3, and pre-existing-debt gotchas
- [[openbuild-icon-and-app-glyph-sources]]: OpenBuild icon is mdi layers-triple (was a cube/box); where each Conduction app's icon/glyph is defined across repos
- [[openregister-example-set-loader]]: occ openregister:example-set:install|remove|list loads a named story data set (cast in openregister, one fragment per app in lib/Settings/example-sets/<set>.json) with a write-nothing --check, exact removal and exit 2 for anything not kept; merged Oct 2026 (openregister #4603 and follow-ups)
- [[openregister-like-operator-query-syntax]]: OpenRegister object lists support a case-insensitive contains filter, `?prop[like]=term` (since #4430, Oct 2026); before it an unknown operator was silently read as IN and matched nothing
- [[or-flow-empty-firing-erases-a-shared-place]]: Two OpenRegister flow traps that each report `completed` while losing the item: a branch firing EMPTY overwrites another branch's output place, and `onError` inside `config` is read by nobody for openregister/hermiq nodes.
- [[or-flow-node-traps-that-report-completed]]: OR flow-engine traps that each produce a step logging completed / itemsIn 1 / itemsOut 1 while doing nothing: object-write without `output` REPLACES the item json, flow-state slots leak with no reaper, and a verdict node that adds a label without removing the queue label re-picks one issue forever.
- [[owner-lookup-runs-as-anonymous]]: A background job's owner-impersonation lookup is refused as Anonymous, because the read that finds the owner runs before the impersonation it sets up
- [[parallel-file-fetch-measured]]: feature/111 parallel file fetch measured at 1.43x on the whole sync (43% of the file cost); the remaining bottleneck is the SERIAL save at ~220ms/file, and concurrency is PER OBJECT not across objects
- [[parity-capabilities-json-link-screen-and-cell-conventions]]: How rows in openspec/parity/capabilities.json link to changes, specs and boards, why competitor cells must be unknown, why a new row key must be added to the hydra schema first, and where dossiq differs (Oct 2026)
- [[parity-is-a-failing-test-set-not-a-failing-job-set]]: A failing JOB can hide a NEWLY failing test inside a job that was already red — judge merge parity on the failing TEST set; and a cancelled run reports few failures and masquerades as parity
- [[php-foreach-byref-over-coalesce-silently-discards]]: PHP: `foreach ($a['k'] ?? [] as &$e)` iterates a TEMPORARY — every write is silently discarded, no warning, no fatal. The `??` makes it an expression, not a variable.
- [[playwright-skips-are-invisible-passes]]: A Playwright test that skips is indistinguishable from one that passes — page.request.post() has no requesttoken, so NC rejects it and skip guards turn that green
- [[publiccode-yml-has-no-extension-keys]]: publiccode.yml rejects unknown keys (an NL: country section is a validation ERROR); declare extra facts as a supports entry with a URI id, which validates even in a 0.4 file
- [[run-phpunit-in-a-worktree-copy-vendor]]: PHPUnit in a git worktree needs only a COPIED vendor/ — not the dev container. A symlinked vendor silently tests the MAIN checkout instead, because composer computes $baseDir from the vendor location.
- [[screens-components-on-board-vs-in-app]]: identity.conduction.nl/screens shows per screen the nextcloud-vue components drawn on the board (components.json) and the ones the app really renders (app-components.json, derived from the app manifest), plus a match status per component (component-status.json from COMP's components.tsv); how each file is generated (17 Oct 2026)
- [[slo-curriculum-api-needs-a-registered-key]]: SLO's opendata.slo.nl curriculum API (kerndoelen, examenprogramma's) is CC-BY 4.0 but every JSON call needs a registered e-mail plus API key; SBB MBO dossiers and SFIA have no usable open licence
- [[spdx-gate-checks-presence-not-value]]: gate-1 spdx-headers passes on a header that names the WRONG licence; only gate-28 license-triangle reads the value against composer.json
- [[specter-token-refresh]]: When Specter push_spec_pipeline shows 'container failed' or 'non-token error' across many specs in seconds, the cause is almost always that secrets/credentials.json has a stale OAuth token. Refresh from ~/.claude/.credentials.json.
- [[the-objecten-api-takes-a-static-token-not-a-zgw-jwt]]: The Objecten API (ZGW Objects API) and Objecttypen authenticate with a static Token header, not a ZGW JWT; a JWT gets 401 on every call
- [[two-generators-one-tracked-file]]: When two generators claim one tracked file they usually disagree on SHAPE, not just content — so the loser's `--check` mode can never pass, and a plain `npm run build` turns the next PR red for a change nobody made.
- [[two-prs-deleted-the-same-key-from-both-sides]]: Two PRs that cannot see each other first duplicated a workflow input, then each removed a different copy — leaving zero, so the job silently skipped instead of failing loudly.
- [[verification-instruments-that-truncate]]: 2026-08-13 — /commits/<sha>/check-runs pages at 30 while PRs carry 33-34 checks, so 'all green' hid a HIGH-severity CodeQL failure; plus cold-vs-safe for disk cleanup
- [[wsl-memory-budget-browser-pool]]: WSL memory budget (22GB of 32GB host), browser pool cut 7→2, and why memory exhaustion happens (concurrent Claude sessions × eager MCP pools)
- [[x-posts-are-unreadable-without-login-read-a-public-mirror]]: Fetching an x.com status URL returns no post content because X requires login; read the post through a public mirror and treat linked articles as possibly promotional
- [[webpack-vue]]: Webpack / Vue 2 Build Notes

<!-- MEMBERS:END -->
