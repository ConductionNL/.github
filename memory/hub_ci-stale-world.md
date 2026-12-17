---
name: hub_ci-stale-world
description: "When a CI or local result describes a different world than the one you meant: stale checkouts, containers and versions, the default branch instead of development, merges, promotions and releases that do not carry the change, lockfiles that decide the version"
metadata:
  type: reference
  node_type: hub
  hub: hub_ci-lies
  visibility: public
---

# Measuring the wrong world

**Belongs here:** memories about a correct instrument pointed at the wrong world: stale sibling checkouts, dev containers and vendored packages, `main` versus `development`, merges, promotions and releases that do not contain what they claim, and lockfiles that pin a version the range hides.

**Not here:** which run or check row of the right commit you read → [[hub_ci-run-state]] · a command whose exit code lied → [[hub_ci-local-verdicts]] · release and branch-protection mechanics → [[hub_release-and-branch-protection]]

## Stale checkouts, containers and versions

- 🔴🔥**HYDRA-GATES RUNS FROM THE TAG, NOT `main`**: 51 commits unreleased, gates 22/53 red fleet-wide → [gates-release-lag](reference_hydra-gates-releases-lag-its-main.md). ⚠️a release arms 4 NEW gates.

- 🔴🔥**THE DEV CONTAINER RUNS AN OLDER APP THAN `development`**: a local "verification" AND its negative control both passed on opencatalogi 2.0.11 while dev was 2.0.14 → [stale-container](reference_the-dev-container-runs-an-older-app-than-development.md). 🔑check `<version>` in the bind-mounted `appinfo/info.xml` first; some `apps-extra/` dirs have a `.git` FILE (worktree), so `[ -d .git ]` lies.

- 🔴🔥**I MEASURED THE WRONG WORLD** → [wrong-version](reference_i-measured-the-wrong-version-three-times.md) · byte-identical bundle → [no-op-commit](reference_a-clean-bisect-can-point-at-a-no-op-commit.md) · only STEP intervals measure → [ci-concurrency](reference_measuring-ci-concurrency-two-ways-that-lie.md) · 🔑`date -u` → [utc-clock](reference_local-shell-time-against-utc-api-timestamps.md).

### 2026-09-03 — a "live defect" that was already fixed: the stale sibling checkout
An agent auditing dossiq's stubs against the real OpenRegister read the SHARED `~/or-flow-batch/openregister` checkout, reproduced `Organisation::setActive()` storing null, and filed openregister#3375. The fix had already merged as **openregister#3354**, hours earlier — and #3354 had also swept the whole class (94 `Entity` subclasses, 686 magic setter names, 256 named-argument call sites, bounded at two real sites) and found the second one, `EndpointLog::setResponse()` storing NULL on every endpoint call log. I closed #3375 as a duplicate after reading the code on `origin/development`; the whole follow-up dispatch (killed four times by an API 529 wave before it ever ran) was unnecessary.

🔑 A shared sibling checkout is a snapshot, not a source of truth. Before filing or fixing a "live defect" found against one, `git -C <checkout> fetch && git log origin/development -3 -- <file>` — or clone fresh. Same family as [[check-for-a-parallel-fix-before-building-one]] and [[absence-in-the-place-i-looked-is-not-absence]].

🔑 Corollary for delegation: when an agent reports a defect it found in a checkout it did not create, verify the defect still exists on current `development` BEFORE dispatching a fix for it. Cheap to check, and it saved a PR here.

**It happened again the same day, and this time a TEST enshrined it.** dossiq's new `StubApiDriftTest` compares all 39 OpenRegister stubs against the sibling checkout at `~/or-flow-batch/openregister`. That checkout sat at #3338 while `development` had moved to #3382, so the test reported `storableWhen()` drift — the stub said `live`, the stale source said `suspended` — and **three separate agents reported it to me as "a pre-existing failure on development"**. The stub was right: openregister#3358 renamed the parameter. CI clones fresh, so CI was green the whole time; only local runs lied. `git -C ~/or-flow-batch/openregister merge --ff-only origin/development` turned 1 failure into 39/39 green with no repo change.

🔑 A drift test is only as current as the thing it compares against. When such a test fails locally, **check the reference's freshness before touching the code under test** — otherwise you "fix" a correct stub to match stale source, and ship the drift the test exists to catch.
🔑 "Pre-existing on development" is a claim about the REPO. Verify it against the repo (a fresh clone, or the API), not against a local working copy that merely happens to be there.

- 🔴🔥**9 E2E FAILS INCL. 3 UNTOUCHED SPECS WAS A **STALE BRANCH**, NOT A FLAKY RUNNER** → [stale-not-flaky](reference_scattered-e2e-failures-mean-a-stale-branch-not-a-flaky-runner.md). 🔑`git log $(git merge-base origin/development HEAD)..origin/development -- tests/`; ⚠️`dev...HEAD` blames YOU.

- 🔴🔥**A VENDORED GATE PACKAGE OLDER THAN CI'S INVENTS FAILURES AND HIDES THE REAL ONE** → [stale-gates](reference_a-stale-vendored-gate-package-invents-failures-and-hides-one.md). 🔑compare the COVERAGE line to CI's.

- 🔴🔥**A TEST READING A SIBLING CHECKOUT IS NOT EVIDENCE**: drift reported BOTH ways in an hour → [sibling-not-evidence](reference_a-test-reading-a-sibling-checkout-is-not-evidence.md). 🔑ask the REMOTE.

### 🔴 AN openregister CHANGE CAN REDDEN EVERY dossiq BRANCH AT ONCE (2026-09-12)

openregister `4b273c7f8` added two optional parameters to
`AuditTrailMapper::createAuditTrailEntry()`. dossiq's test stub fell behind and
`StubApiDriftTest` reddened all six PHPUnit legs on dossiq `development` for about
an hour (fixed in dossiq#2554). A branch cut before that reads its own PHPUnit
failure as its fault.

🔑 The drift test **skips silently** without a sibling `openregister` checkout, so
a local run shows nothing. When changing a shared openregister signature, expect
the leaf apps' stubs to need the same change.

- 🔴🔥**THE SHARED `.github` AND `hydra` CHECKOUTS ARE MONTHS STALE, AND A GATE RUN OUT OF THEM RETURNS A CONFIDENT WRONG NUMBER** → [stale-checkouts](reference_the-shared-checkouts-are-stale-and-tools-read-from-them-lie.md). 🔑`.github` was 64 behind: 181 credited vs 206 on the real gate, because the extractor's pre-#753 shim takes over SILENTLY. `diff-check.sh` is on hydra `development`, not `main`.

- 🔴**A LIVE CONTROL PASSED ON A CACHED BUNDLE** (`?v=` follows app version) → [cached-bundle](reference_a-live-control-can-pass-on-a-cached-bundle.md). 🔑CDP cache off + in-page marker.

## The default branch is not development

- 🔴🔥**SECURITY IS MEASURED ON `main`, FIXED ON `development`**: 7/12 apps had a vulnerable lock on main while dev was patched → [security-on-main](reference_security-is-measured-on-main-but-fixed-on-development.md). 🔑the release train IS the security fix.

- 🔴🔥**HYDRA'S `main` IS 721 COMMITS STALE; WORK LIVES ON `development`** → [hydra-main-stale](reference_hydras-default-branch-main-is-721-commits-stale.md). Cost 2 closed PRs.

### Code search indexes ONLY the default branch (2026-09-12)

I nearly reported that `hydra/scripts/diff-check.sh` **did not exist**. Three independent reads agreed: `gh api .../contents/scripts` showed no such file, `?ref=main` returned 404, and `gh search code "diff-check.sh" --owner ConductionNL` returned nothing. A subagent had reached the same conclusion from its own checkout.

All three were consistent, and all three were answering a question I had not asked. The file existed on `development`, merged an hour earlier by hydra#659.

🔑 **`gh api .../contents/<path>` defaults to the DEFAULT branch, and `gh search code` INDEXES only the default branch.** So on a repo whose real work lives on `development`, "code search finds nothing" is not evidence of absence. It is evidence about `main`. Always resolve the PR (`gh pr view <n> --json files,baseRefName`) before concluding a file was never written.

⚠️ **The real defect was worse than a missing file, and narrower.** CLAUDE.md made the script step 1 of the mandatory verification order fleet-wide, while it was reachable only on a non-default branch, stranded behind a conflicting 886-file release (hydra#638). A session that follows the instruction, finds nothing and falls back to `check:strict` produces exactly the behaviour the rule was written to stop **while believing it complied**. Same shape as the rest of this hub: **an instruction that cannot execute looks identical to one that was followed.** Fixed by cherry-picking onto `main` (hydra#663, issue #661).

🔑 **A check result is attached to a COMMIT SHA, not to a branch.** After moving the same commit from `fix/…` to `hotfix/…` (the branch policy allows only `beta`, `hotfix/*`, `release/v*`, `dependabot/*` into `main`), the PR showed `branch-protection / check-branch` FAILING, and its log named the deleted branch. Both runs sat on the one sha: 13:18:29 failure, 13:19:42 success. The rollup surfaced the stale one. `gh api repos/<r>/commits/<sha>/check-runs` lists them all with timestamps; sort before believing a verdict.

**Same root cause, third form: `git clone` checks out the DEFAULT branch.** On this fleet `main` can be hundreds of commits behind `development` (hydra `main` was stranded behind an 886-file release; dossiq `main` left a fresh clone **278 commits** behind on 2026-09-12, where the agent assumed ordinary drift of about 5). A brief that says "clone the repo" and "open the PR `--base development`" is not enough: say **`git clone -b development`** or checkout development immediately. The tell is a rebase that conflicts in files your change never touched.

- 🔴🔥**`gh api .../contents/<f>` AND `gh search code` READ THE DEFAULT BRANCH (`main`), MONTHS BEHIND `development`**: I read ^2.37.0 fleet-wide and reported a good release as reaching nobody → [contents-default-branch](reference_gh-api-contents-reads-the-default-branch-which-is-months-stale.md). 🔑`?ref=development`; a RANGE is permission, the LOCKFILE is the decision.

## Merges, promotions and releases that do not carry what they claim

- 🔴🔥**A PROMOTION CONFLICTS UNTIL THE MERGE BASE MOVES**: 13/19 stuck on `info.xml`; a `-s ours` merge changing NO file fixed all 20 → [merge-base](reference_a-promotion-conflicts-until-the-merge-base-moves.md). ⚠️a plain merge resurrects deleted `.forgejo/`. 🔑three-dot diff.

- 🔴🔥**PROMOTIONS CONFLICT BECAUSE RELEASE BUMPS NEVER COME BACK DOWN** → [converge-branches](reference_converging-development-beta-and-main.md). 🔑sync branch off the DOWNSTREAM ref, `--ours` on version files only; **a 0-file merge IS the payload**. ⚠️`gh pr merge` needs **`--admin`** (rulesets require 1 review, OrgAdmin-only bypass).

- 🔴🔥**SQUASHING A PROMOTION PR REVERTS THE TARGET'S COMMITS** (🔑`behind_by`, use `--merge`) → [promo-squash](reference_squashing-a-promotion-pr-reverts-the-targets-commits.md) · diffed against its target it measures nothing → [promotion-base](reference_a-promotion-diffed-against-its-target-measures-the-wrong-thing.md) · always pass `?ref=` → [first-commit-green](reference_a-pr-green-describes-only-its-first-commit.md).

- 🔴🔥**A MERGED PR MAY NOT CARRY THE COMMITS YOU PUSHED**: dropped 2 fixes, left development RED → [merged-partial](reference_a-merged-pr-may-not-carry-the-commits-you-pushed.md). 🔑grep CONTENT per fix.

- 🔴🔥**MERGED ≠ STILL THERE**: a refactor silently dropped a merged change → [refactor-dropped](reference_a-refactor-dropped-a-merged-behaviour-change.md).

- 🔴🔥**`git cherry` CANNOT SEE A SQUASH MERGE**: merged branches look unmerged forever → [pr-head-sha](reference_the-merged-pr-head-sha-settles-a-squash-merged-branch.md). 🔑test the merged PR's `headRefOid` vs the local tip.

- 🔴🔥**A FIX MERGED TO `main` IS REVERTED BY THE NEXT PROMOTION**: the back-merge is `-s ours`, 0 files, carries NO content → [main-fix-reverted](reference_a-fix-merged-to-main-is-reverted-by-the-next-promotion.md). 🔑land fixes on `development`; verify by CONTENT, not by MERGED.

### 2026-09-03 — the release job RACES the merge it claims to contain
Measured on dossiq, not inferred: PR #1729 merged at 10:26:44Z as `1582f4a6`. The tag `v0.3.12-unstable.20260903102722` was published 10:30 and points at `e2a22a7e`, whose compare against the merge is **`status=diverged, ahead_by=1, behind_by=1`** — i.e. the release bot computed its version bump from a checkout taken BEFORE the merge, committed the bump on that stale base, and tagged it. The release's own notes carried #1729's title. The next tag (`…103449` → `6303e405`) was the first one actually containing the code.

Consequences: an acceptance rig installed "the release with the fix" and reproduced every defect the fix removes; only grepping a marker symbol inside the installed tree exposed it. See [[a-release-tags-title-does-not-name-its-content]].

🔑 **CORRECTED 09-03 after reading the workflow (ConductionNL/.github#672).** My first diagnosis named the wrong remedy twice:
- **`concurrency` was already present and working.** Run 1 (push `9990c251`, 10:26:30) held the group; run 2 (#1729's merge, 10:26:44) genuinely queued 11 minutes behind it. Serialization does not make a checkout current — **the run that goes FIRST is precisely the stale one**, and it tags ~3 minutes later from the base it checked out. `actions/checkout` was correct throughout: it took `github.sha`.
- **The ancestry assertion I proposed would have PASSED.** The tag IS a descendant of its own triggering sha; it is simply not a descendant of the merge that landed afterwards. An assertion that only relates a tag to its own trigger cannot see this class at all.
- What made it invisible: `generateReleaseNotes: true` builds the notes from the repo's PR history, not the tag's ancestry, so the release confidently credited a PR it did not contain.
The real fix (merged, single reusable `release.yml` that all 21 callers pin to `@main`): a read-only **freshness guard** immediately before the version-bump commit — `git ls-remote` the ref, and fail loudly if it advanced or was rewritten since checkout — placed before the first step with any effect outside the runner, so a blocked run leaves no branch, PR, tag, package or App Store entry. The ancestry assertion stays anyway, because it catches a second timing-independent route: `bump_sha` has a reuse path that adopts an existing `release/v<version>` head straight from `ls-remote`, a commit the run never inspected. A ~1-2 minute residual window remains between guard and tag (packaging); closing it needs a compare-and-swap on the tag.
🔑 The meta-lesson: **check whether your proposed guard would actually have caught the incident you are guarding against.** Mine would not have. Until then, NEVER trust a tag's title or timestamp: compare the tag's target against the merge commit (`gh api repos/<o>/<r>/compare/<mergeSha>...<tagSha>` — anything but `ahead`/`identical` means the release does not contain it).

### 2026-09-05 — 8 apps shipped 31 steps that reached no instance, and the release PR was the reason
Nextcloud gates BOTH migrations and **`<post-migration>` repair steps** on `<version>` in `appinfo/info.xml`. Measured across all 21 fleet apps: **8 had stranded steps** (dossiq 3, decidiq 16, pipelinq 4, hermiq 3, humaniq 2, buildiq/integriq/planninq 1 each) — the version had not moved since the newest step was added, so `occ upgrade` skipped the app entirely and the step never ran. dossiq's `RealignStatutoryVocabulary` is how corrupted confidentiality values survived on a live instance while the upgrade reported success.

🔑 **The correction that mattered:** `RealignStatutoryVocabulary` is a `lib/Repair/` step, not a migration, and **6 of the 8 stranded apps ship no `lib/Migration/` at all**. A check scoped to migrations (openregister#3451's script) would have caught none of them. The subject is the **runnable set**: a `Version<n>Date<n>` migration, or any class named in `<pre-migration>`/`<post-migration>`. `<install>` is excluded (no `installed_version` to compare on a fresh install), and so are traits and helpers — decidiq ships sixteen `Migrate*.php` classes core never runs.

🔑 **Why it kept happening, and this is the systemic part:** each of the eight already had an open `chore(release)` PR carrying exactly the bump it needed — and **the release workflow closes and reopens that PR on every push to `development`** (buildiq burned through three in one day). So the bump is real, human-gated, and perpetually superseded, while `development` is what demo instances bind-mount. The fix has to live in the change that adds the step, not in a release PR that is always about to be replaced.

Fixed: one bump PR per app, all merged, re-measured zero stranded across 21. Prevented: **gate-109 `migration-version-bump`** in hydra-gates (`.github#690`), delta-scoped on `HAVE_DELTA_BASE`, planted fixture carrying two independently fatal defects so a migration-only checker cannot pass for free. Replayed against the incident commit `dossiq@70cda737`: it FAILs and names the file.

- 🔴🔥**A PARALLEL EXTRACT-METHOD DROPS YOUR NEW CTOR ARG, NO CONFLICT** → [ctor-arg-dropped](reference_a-parallel-refactor-of-the-call-site-drops-your-new-constructor-argument.md). 🔑re-read `git show origin/development:<file>` AFTER an admin merge.

## Lockfiles and dependency versions

- 🔴🔥**A STALE DEPENDABOT BRANCH BLAMES THE BUMP** → [stale-dependabot](reference_a-stale-dependabot-branch-blames-the-bump.md). 🔑**run the OLD version against CURRENT code first, in a THROWAWAY copy.**

- 🔴🔥**A LOCKFILE REGEN SHIPPED A COMPONENT REWORK**: a stylelint PR moved `@nextcloud/vue` 2 minors into 11/20 apps → [lockfile-rework](reference_a-lockfile-regeneration-shipped-a-component-rework.md). 🔑`resolved to`+timeout = UNSTABLE, not absent.

### 2026-09-05 — "a product decision" that was a lockfile pin
`validate` failed fleet-wide with `/store must have required property 'schema'`, reproducing on untouched `development`, so it blocked every open PR in 9 of 21 apps. An agent reported it as needing a product call, because `store.schema` is "the remote schema slug the registry serves" and picking one is a contract decision. Reasonable, and wrong.

Measured instead: nc-vue **2.35.0 / 2.35.2 / 2.36.0** declare the `store` block `required: ["schema"]` outright; **2.36.4** replaced that with an `anyOf` — *an objects store names `schema`, a configuration store names `types`*. The affected apps ship a **configuration** store, which 2.36.4 accepts. openregister's `package.json` already said `^2.36.0` while its **lockfile pinned 2.36.0**, so the caret was satisfied and the strict schema shipped anyway.

🔑 Before accepting "this needs a decision" on a validation error, **diff the validator across versions**. A required-property error can be a library that briefly required it, not a contract you owe an answer to.
🔑 The tell was that the block already carried a legitimate alternative key (`types`), and no app in the fleet supplied `schema` — a rule nobody satisfies is usually the rule that is wrong.
🔑 Same family as the caret-vs-lockfile trap: `^2.36.0` in `package.json` proves nothing; read the lockfile.

**⚠️ MY OWN MEASUREMENT WAS WRONG TWICE, and the agent corrected both.** (a) The `anyOf` landed in **2.36.1**, not 2.36.4 — I tested only 2.36.0 and 2.36.4 and reported the first version I happened to check as the first that fixed it. **Bisect the window; do not report an endpoint you sampled as the boundary.** (b) I called it fleet-wide on the strength of "13 apps ship a store block with no `schema`" — but only **openregister** actually failed, because the other twelve already lock 2.36.1+. I measured the MANIFEST and inferred the verdict, instead of validating each manifest **against the version that app has locked**. Sweeping the actual `Spec Validation` runs settles it in one pass and would have said "one app" immediately. Exactly [[a-wrong-measurement-is-worse-than-a-short-exemption-list]], committed by me.
🔑 Why openregister alone: the 2026-09-04 `feat(chrome): give <app> a Store` commits added the store block **and** bumped nc-vue in the same commit; openregister's added the block and left the lockfile at 2.36.0. **When a feature needs a library version, the bump belongs in the same commit** — the one app that split them is the one that broke.

### Sixteen red jobs that are one broken install (2026-09-12)

decidiq `development` showed **16 failing jobs** and shillinq **23**: eslint, stylelint, frontend build, l10n, unit tests, npm audit, licence, gates. All of them were `npm ci` dying at step one with `EUSAGE`, because `package.json` and `package-lock.json` disagreed.

🔑 **When EVERY frontend job fails at once, read the install, not the jobs.** A per-job triage of sixteen failures is sixteen readings of the same sentence.

⚠️ **The `main` → `beta` → `development` sync CREATES the desync.** Measured with `npm ci` itself on all 21 apps: `main` clean everywhere, `development` broken on two. The merge carries `main`'s `package.json` across and keeps `development`'s `package-lock.json`. **Git reports no conflict, because they are separate paths.** So a dependency bump that is genuinely green on `main` breaks `development` on arrival. Filed ConductionNL/.github#766. A repair cannot copy `main`'s lock either: `development` legitimately carries ranges of its own, so regenerate with `npm install --package-lock-only`.

⚠️ **Measure with the toolchain CI pins, not the local default.** The first pass used local npm 10.8.2 without the repo `.npmrc` and produced a **different, wrong error** (`ERESOLVE` about an unrelated plugin) that would have sent the diagnosis chasing a phantom. CI pins Node 24.11.1 / npm 11.19.1, ten of 21 repos carry `legacy-peer-deps=true`, and `min-release-age` only exists in npm 11.

🔑 **`npm install` succeeding is NOT evidence that `npm ci` will.** Verify from a deleted `node_modules` with the command CI actually runs.

🔑 **And the blast radius is every open PR, not just the branch.** GitHub Actions checks out the **merge of head into base** for `pull_request` events, so a red base reddens every PR that never touched the cause. One agent correctly refused to merge the broken base into its clean branch rather than importing the red to make its own PR look consistent.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (44)

- [[a-branch-switch-desynchronises-the-app-from-its-tests]]: js/ is gitignored and the container bind-mounts the checkout, so switching branches leaves the running app built from the OLD branch while the tests are the new one.
- [[a-clean-bisect-can-point-at-a-no-op-commit]]: A textbook bisect — green on the parent, red on the child, one commit between — implicated a dependency bump whose JS bundle was byte-identical to the version it replaced; the failure was a flake
- [[a-constant-bundle-cache-buster-lets-a-long-lived-browser-mix-chunks]]: dossiq serves every bundle as ?v=<fixed hash>, so a long-lived browser tab can load a fresh entry chunk with a cached older chunk after a rebuild and throw 'Cannot read properties of undefined (reading 'call')' or render an empty admin page.
- [[a-css-only-injection-on-older-component-markup-misreports]]: Measuring a board with development's CSS injected into :8080 while it still runs older nc-vue component markup gives false numbers; update :8080 to the real build and measure once.
- [[a-fix-merged-to-main-is-reverted-by-the-next-promotion]]: The fleet back-merge is a `-s ours` merge that changes 0 files, so it moves the merge base without carrying content. A fix merged directly to main is therefore silently reverted by the next development->beta->main promotion.
- [[a-landing-checkout-without-node-modules-fails-check-manifest]]: When a landing or lane checkout loses or has stale node_modules/vendor (disk cleanup, pause), check:manifest and check:specs fail with 'No v2 schema candidate resolved', which looks like a broken PR
- [[a-live-control-can-pass-on-a-cached-bundle]]: A live browser control run (old code rebuilt) passed because Chrome served the cached fixed bundle; Nextcloud's ?v= hash follows the app version, not the build
- [[a-lockfile-regeneration-shipped-a-component-rework]]: An unrelated stylelint PR regenerated the lockfile and silently moved @nextcloud/vue two minors, shipping a reworked NcSelect to 11 of 20 apps — only one E2E suite noticed, and the failure said 'not stable', not 'not found
- [[a-merged-pr-may-not-carry-the-commits-you-pushed]]: A PR merged by someone else can land an older head, silently dropping commits you pushed later, and MERGED tells you nothing about which ones.
- [[a-parallel-refactor-of-the-call-site-drops-your-new-constructor-argument]]: Git merged a new ctor param and a parallel extract-method of its only call site cleanly, leaving development unable to construct the class at all
- [[a-pr-green-describes-only-its-first-commit]]: pull_request types without `synchronize` pins a PR's green to its opening commit — and the sweep I ran to find it read `main` instead of `development` and produced a wholly wrong answer twice
- [[a-promotion-conflicts-until-the-merge-base-moves]]: 13 of 19 development→beta promotions were CONFLICTING because beta's release version bumps never came back down; a -s ours merge that changes NO file fixes all of them, because the payload is the ancestry, not the content
- [[a-promotion-diffed-against-its-target-measures-the-wrong-thing]]: Diff-scoped gates and the coverage ratchet take the PR target as base, which makes a beta-to-main promotion look like thousands of commits of new code
- [[a-refactor-dropped-a-merged-behaviour-change]]: A \"one job per tool family\" refactor silently removed a merged behaviour change; the second regression hid inside a condition the refactor KEPT, so the clause looked intact
- [[a-release-tags-title-does-not-name-its-content]]: A dossiq -unstable release carried PR #1729's title but not its code; only grepping a marker symbol inside the installed tree caught it
- [[a-rerun-does-not-pick-up-a-main-workflow-fix]]: gh run rerun re-uses the original run's resolved reusable workflow, so a fix merged to .github@main never reaches it — only a fresh run does.
- [[a-stale-dependabot-branch-blames-the-bump]]: A dependabot branch tests a bump against code that has since been fixed, so the tool gets blamed for findings the codebase already resolved
- [[a-stale-vendored-gate-package-invents-failures-and-hides-one]]: An app's vendored conduction/hydra-gates older than CI's fails gates that pass in CI and omits gates CI runs, so you chase failures that do not exist while the real one is unrunnable locally.
- [[a-test-reading-a-sibling-checkout-is-not-evidence]]: StubApiDriftTest compares tests/Stubs against ../openregister, another session's live working tree; it reported drift in BOTH directions within an hour as that checkout changed branch
- [[a-workspace-vendor-can-be-stale-against-its-own-lock]]: apps-extra/<app>/vendor can hold older packages than its composer.lock says, so a matching lock is no proof the vendor is current; compare vendor/composer/installed.json to the lock
- [[an-in-place-deploy-from-a-branch-reverts-newer-live-files]]: Copying 'the files my branch changes' into a shared demo container reverts files other lanes deployed after the branch was cut; take the file list from the branch's own commits and copy from merged development, never from a branch behind it
- [[apps-lock-an-old-hydra-gates-so-local-gates-disagree-with-ci]]: Every app's composer.lock pins conduction/hydra-gates v1.18.0 (10 Sep) while CI runs the gates from .github @main, so a local gate run through vendor/ can fail what CI passes (gate 64 on NC35 preludes, 16 Oct 2026)
- [[ci-pinned-a-dependency-the-app-is-not-built-on]]: hrmq's CI cloned openregister at ref main while the app is developed against a checkout 3644 commits ahead — CI reported the resulting 403 as an application bug for weeks
- [[converging-development-beta-and-main]]: Promotions conflict because release version bumps never come back down; the fix is a sync branch off the DOWNSTREAM ref resolving only version files to --ours, and a 0-file merge is the payload, not a no-op
- [[gh-api-contents-reads-the-default-branch-which-is-months-stale]]: I measured what every app pins by reading package.json over the API without a ref, got main instead of development, and told Ruben a correct release had reached nobody.
- [[github-runners-vary-in-cpu-even-on-arm64]]: GitHub-hosted runners land on different CPUs (x64 up to 2x apart; arm64 is Neoverse-N2 or V3); a benchmark must pin the CPU with a guard and retry
- [[hydra-gates-releases-lag-its-main]]: Apps run gates from the composer package, not from .github main, so a fix merged to main changes nothing until a tag is cut, and gates fail fleet-wide meanwhile.
- [[hydras-default-branch-main-is-721-commits-stale]]: hydra's GitHub default branch is `main`, but all work lives on `development`, which was 721 commits ahead on 2026-08-30. Reading `main` reports work as missing that shipped weeks ago.
- [[i-measured-the-wrong-version-three-times]]: Three wrong diagnoses in one session, each from testing a real artifact that answered about a different world than the one in question
- [[local-gate-suite-56-commits-stale]]: Reproducing CI's hydra-gates locally needs the suite from .github@main; a stale local checkout is a DIFFERENT instrument and its counts silently disagree
- [[local-shell-time-against-utc-api-timestamps]]: Comparing the shell's local clock to GitHub API timestamps (always UTC) invented a 2h hang out of a 14-minute job — and a full causal story blaming my own commit.
- [[measuring-ci-concurrency-two-ways-that-lie]]: Two plausible ways to measure GitHub Actions concurrency both gave wrong answers (53/78 and 442); only step-derived intervals measure execution
- [[roave-security-advisories-pinned-stale]]: roave/security-advisories is `dev-latest` in composer.json but the LOCKFILE pins a commit — fleet was 3-5 months stale, so the guard silently stopped guarding and live CVEs got in
- [[scattered-e2e-failures-mean-a-stale-branch-not-a-flaky-runner]]: Nine E2E specs failed on my branch and were green on development; three were files I never touched, and I read the spread as a degraded runner. The branch was 17 commits behind and running a test development had deliberately changed.
- [[security-is-measured-on-main-but-fixed-on-development]]: Dependabot alerts and composer advisories are scanned on the DEFAULT branch (main), but the fleet fixes dependencies on development. So a fix can be done and the alert still open, and main can be vulnerable while development is clean.
- [[squashing-a-promotion-pr-reverts-the-targets-commits]]: A branch-to-branch promotion PR must be merged with a MERGE commit — squashing it applies the diff and silently reverts every commit the target branch has that the source lacks
- [[stale-checkout-made-me-fix-a-gate-ci-never-runs]]: The .github submodule checkout was 29 commits behind main, so I reproduced a gate finding against an implementation CI does not run, rewrote it, and overwrote a test suite I could not see
- [[stale-local-checkouts-fake-wip]]: apps-extra local checkouts run 26-99 commits behind origin/development — their 'uncommitted WIP' is usually a STALE re-derivation of work already upstream; committing it REVERTS upstream. Plus npm min-release-age + Codeberg PR/push gotchas from the 2026-07-12 fleet sweep.
- [[the-dev-container-runs-an-older-app-than-development]]: I 'verified' an opencatalogi fix locally and its NEGATIVE CONTROL passed too — the container ran 2.0.11, predating the whole rework. Check the installed version before trusting any local run.
- [[the-merged-pr-head-sha-settles-a-squash-merged-branch]]: A squash-merged branch looks permanently unmerged to `git cherry`, so patch-equivalence UNDER-reports safety. The cheap decisive test is the merged PR's headRefOid vs the local tip — it settled 200 of 254 ambiguous branches in one pass.
- [[the-shared-checkouts-are-stale-and-tools-read-from-them-lie]]: The workspace .github and hydra checkouts are months behind, so a gate run out of them returns a confident wrong number instead of an error
- [[unpinned-cross-repo-dep-makes-green-stale]]: OpenRegister is installed unpinned at CI time — it can red a whole app's suite with NO commit there, and every green badge predating the change is meaningless
- [[unpublished-npm-pin-green-from-cache]]: The whole fleet pinned @conduction/nextcloud-vue@3.0.0-vue3.* after that line was UNPUBLISHED from npm — every npm job kept passing from the Actions cache, so the breakage was invisible for two days
- [[verify-executing-code-not-the-deployed-bundle]]: A correct deploy + a 'fresh' browser session can still execute the OLD bundle — prove which code is running by reading $options.methods.X.toString() BEFORE clicking anything destructive

<!-- MEMBERS:END -->
