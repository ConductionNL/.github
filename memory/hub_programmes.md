---
name: hub_programmes
description: "Programmes and projects (project memories): goals, ledgers, state, decisions, both active and completed"
metadata:
  node_type: hub
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-21T12:54:25.768Z
  visibility: public
---

# Completed programmes & their lessons

**Belongs here:** a multi-step body of work with its goal, ledger location, status and outcome; per-app state and roadmaps.
**Not here:** a reusable lesson from a programme → the topic hub, linked from the programme

## hrmq refactor — ✅ wave 1 merged 2026-08-20 — [programme](project_hrmq-refactor-programme.md)
- **0 permissions ⇒ every user reads every payslip**; tenant boundary = URL PARAM. 🔴**P0 sentinel unsubstituted.**
- 🔴🔥**A GATE THAT SUPPLIES THE CONDITION IT TESTS CAN ONLY PASS** → [gate-supplies](reference_a-gate-that-supplies-the-condition-it-tests.md) · 🔴🔥**A DEV-ONLY GUARD IS A PRODUCTION CRASH** → [dev-only-guard](reference_a-dev-only-guard-is-a-production-crash.md) · 🔴🔥**CI PINNED A DEP THE APP ISN'T BUILT ON** → [ci-pin](reference_ci-pinned-a-dependency-the-app-is-not-built-on.md).

## Decidesk "Back to Six" — ✅ MERGED 2026-08-20 — [programme](project_decidesk-back-to-six.md) · [archive](archive_memorymd-compaction-2026-08-21.md)
- onboarding→**hrmq (NOT hermiq!)** · subagents NO git ops.
- 🔴🔥**IDOR *AND* `gate-7: PASS` ON THE SAME DIFF** → [coi-idor](reference_conflict-of-interest-endpoints-are-idor-and-gate7-passed.md) 🔑**follow the id into the SERVICE** · 🔴🔥**`read`-ONLY AUTH BLOCK CLOSED create/update** → [read-only-block](reference_a-read-only-authorization-block-broke-writes-again.md) · 🔴🔥**AUTO-MERGE GATE WRONG 3 WAYS** → [merge-gate-stale](reference_pr-merge-gate-reads-stale-and-uncomputed-state.md) 🔑**every gate change needs a must-PASS *and* must-FAIL control.**
- 🔴🔥**`list` IS NOT AN OR ACTION** → [list-not-an-action](reference_list-is-not-an-openregister-action.md) · 🔴🔥**"public" ≠ ANONYMOUS ACCESS** → [public-not-anon](reference_register-baseline-public-is-not-anonymous-access.md).

## Fleet dependency debt — ✅ cleared 2026-08-21 — [programme](project_fleet-dependency-debt-clearance-2026-08-21.md)
- Majors landed; rest closed on **nc-vue peer ranges**. 🔑**the blocker was almost never the library — a stale branch or a stale DOUBLE.**
- 🔴**gate-69 comes from `.github@main`, ABSENT from vendored v1.8.2** — fails PRs that never touched the manifest.
- 🔴**doriath banners may render EMPTY** — schema binds banner→`props`; `content` is `additionalProperties:true`, NO gate can tell (#327).

## Fleet → beta — ✅ 18/18 released 2026-08-20 — [programme](project_fleet-beta-checkup-2026-08-20.md)
- 🔴🔥**A FILE-LEVEL MERGE CHECK MISSES CONTENT LOST INSIDE RESOLVED FILES** → [merge-content-loss](reference_a-file-level-merge-check-misses-content-loss.md) · **`.[0]` IS NOT "LATEST".**

## Release plumbing — 🔧 fixed 2026-08-21 — [archive](archive_memorymd-compaction-2026-08-21.md)
- 🔴🔥**A RELEASE WORKFLOW THAT RELEASES ITS OWN BUMP** → [release-loop](reference_a-release-workflow-that-releases-its-own-bump.md) — bump has `[skip ci]`, the MERGE doesn't; dev never settles, CANCELS ITS OWN CI. Fixed .github#532. ⚠️`gh run list --commit` lags.
- 🔴🔥**PROSE CONTAINING THE TAG A SCANNER KEYS ON** → [prose-tag](reference_prose-containing-the-tag-a-scanner-keys-on.md). 🔑**assert on the EXTRACTED VALUE, not on how the file looks.**
- 🔴**153-char label vs GitHub's 100 killed openspec-sync fleet-wide** — .github#529. 🔑**truncate ALL branches.**

## Learniq (ex-scholiq) nav — ✅ MERGED 2026-08-20
- 🔴🔥**ROUTABLE IS NOT REACHABLE** → [routable-not-reachable](reference_routable-is-not-reachable.md) · 🔴🔥**A STUB WHOSE PATH AND NAMESPACE DISAGREE NEVER LOADS** → [stub-path](reference_a-stub-whose-path-and-namespace-disagree-never-loads.md) · 🔴**dev push runs concurrency-cancelled** → [release-loop-outruns-ci](reference_the-release-loop-outruns-ci-so-development-is-unverified.md) · 🔴🔥**A `*/` IN DOCBLOCK PROSE TRUNCATES THE FILE** → [detail](evergreen-refs.md#a--inside-docblock-prose-truncates-the-file-for-a-comment-stripping-scanner).

## Speech / voice composer — ✅ nc-vue 2.9.0 — [programme](project_speech-services-voice-composer.md#index-detail-moved-out-of-memorymd-2026-08-20)
- 🔴🔥**THE BROWSER SPEECH ENGINE IS A CLOUD ENGINE** · 🔴🔥**REGISTERED IS NOT REACHABLE** → [registered-not-reachable](reference_registered-is-not-reachable.md) · 🔴🔥**A `data()` THAT READS A COMPUTED KILLS THE PAGE** → [data-computed](reference_a-vue-data-that-reads-a-computed-kills-the-page.md).

## app-versions advisories — ✅ 4 PRs merged 2026-08-21 (#167 #168 #169 #171)
- 🔴🔥**THE APP STORE PUBLISHES NO ADVISORIES AT ALL — 87 of 88 apps were asked a question their source cannot answer, and `error: null` stored the silence as "clean"** → [appstore-no-advisories](reference_the-app-store-publishes-no-security-advisories.md). Real data is `nextcloud/security-advisories` (277 advisories / 389 entries / 53 packages).
- 🔑**66.5% of entries are multi-lower-bound: AND collapses them and reports a VULNERABLE instance SAFE; OR flags a PATCHED one.** Branch = `major.minor`, one patch per branch — validated 0 false positives / 0 misses over the corpus.
- 🔑**Package names are display names, not app ids** (`Talk`→`spreed`, `Team Folders`→`groupfolders`, both `User OIDC` and `user_oidc`); index INSTALLED apps too or bundled apps (`Photos`, `Flow`) never resolve.
- Measured on a live 88-app instance: **251 of 389 entries actionable, 10 apps + the server**, against 1 app before.

## Closed programmes moved out of MEMORY.md (2026-08-29)

- [project_fleet-pr-backlog-2026-08-24.md](project_fleet-pr-backlog-2026-08-24.md) — the 2026-08-24 sweep: 305 → 91 PRs.
- ✅ **CLOSED:** [backup-validated-against-itself](reference_a-backup-validated-against-itself.md) · [human-workflows](project_human-workflows-on-or-flow.md) · [flow-sync](project_flow-native-sync-open-work.md) · [local-llm](project_local-llm-ollama-hermes.md).
- [project_flow-definition-versioning.md](project_flow-definition-versioning.md) — ✅ runs pinned to a flow VERSION; auth deliberately NOT pinned; back-fill is half the change.
- [project_case-flow-and-object-attribution.md](project_case-flow-and-object-attribution.md) — ✅ dossiq case flow + OR run/node audit attribution; audit seed v1→v2 is ONE-WAY.

## Moved out of MEMORY.md 2026-08-31 (index load limit)

Still live; every link works.

- [project_connext-demo-environments.md](project_connext-demo-environments.md): 🚧 21 per-app demo composes + setup pages + academy tutorials. 🔴website deploy BROKEN on a Cloudflare auth error.
- [reference_forms-are-process-steps-programme.md](reference_forms-are-process-steps-programme.md): 🚧 hrmq auto-forms render the DATA MODEL, not the process step.
- [project_fleet-ci-queue-saturation-2026-08-27.md](project_fleet-ci-queue-saturation-2026-08-27.md): 🚧 CI was QUEUED not slow: 60-job ceiling. 🔴main 17/21 & beta 18/21 UNPROTECTED.
- [project_decidiq-example-sets.md](project_decidiq-example-sets.md): 🚧 334 unchosen seeds → 4 pickable sets; link 1 of "NO government/VvE code". ⚠️`decision-template`: 84 rows, NO UI.
- [project_shillinq-compliance-programme.md](project_shillinq-compliance-programme.md): 🚧 compliance + begroting.
- [project_in-flight-2026-08-30-ci-stall.md](project_in-flight-2026-08-30-ci-stall.md): 🚧 5 PRs open when Actions stalled org-wide (0 running). ⚠️CANCELLED reds are phantoms.
- [project_fleet-gate-drift-routine.md](project_fleet-gate-drift-routine.md): ✅ Friday merge fixed (`--admin` + author trust, #643). ⚠️drift-sweep RED means the FLEET was red — it is reporting, not broken.
- [project_opencatalogi-federation-rotterdam-portal.md](project_opencatalogi-federation-rotterdam-portal.md): no `publicationDate` ⇒ invisible.

## Moved from MEMORY.md 2026-09-05 (verbatim)

- [project_dossiq-debt-to-zero.md](project_dossiq-debt-to-zero.md): ✅ 2026-09-04 dossiq eslint 823→0, phpcs 435→0, E2E green. 🔑e2e rig at `~/e2e-dq/` (:8666, `occ upgrade` before seeding); 4 defects found BY the debt work.
- [project_planninq-owns-the-project.md](project_planninq-owns-the-project-entity.md): ✅ 2026-09-04 project WBS pipelinq→planninq, 9 PRs/4 repos; pipelinq reads via a `requiredApp` WIDGET (the leaf's JS half was dark).
- [project_proposals-are-cases.md](project_proposals-are-cases.md): ✅ dossiq voorstel/parafering retired 2026-09-04 (#1796); a proposal is a case type needing a decision. 🔑an UNKNOWN guard type fails CLOSED.
- [project_dossiq-demo.md](project_dossiq-demo-and-silent-defects.md): ✅ dossiq demo caseload + 7 silent defects, merged 2026-09-03.
- [project_app-chrome-seven-items.md](project_app-chrome-seven-items.md): ✅ 2026-09-04 ADR-114 chrome DONE; gate-107 blocking on all 5 items, 20/20 apps pass; 18 Stores (keepiq exempt); store is declarative, NO app backend.
- [project_one-queue-is-a-filter.md](project_one-queue-is-a-filter-not-a-record.md): ✅ 2026-09-04 queue records retired (pipelinq) + Queue page added (dossiq); `occ openregister:schemas:prune-retired` on upgrade.

## Moved out of MEMORY.md, 2026-09-08


## Moved from MEMORY.md 2026-09-11 (index over budget)

- **APP SIGNING** ✅19/21, 19 published 09-07; ⚠️humaniq+planninq have NO cert → [cannot-release](reference_seven-fleet-apps-cannot-publish-a-release.md) · [crt-beside-csr](reference_the-issued-certificate-sits-beside-the-csr.md). **APP STORE: 4 ACCOUNT-WIDE LIMITS** → [appstore-429](reference_the-app-store-throttles-the-whole-fleets-releases.md).

- **openregister lifecycle chain** (09-11): conditions #3601 and autoWhen #3615 MERGED; `lifecycle-graph-enforcement` is the remaining link and owns a SHIPPED fail-open gap (a graph-mode lifecycle field is ungated on the save path) → [lifecycle-chain](project_openregister-lifecycle-chain.md).

- 🚧 [buildiq-demo-fix-round](project_buildiq-demo-fix-round.md): 2026-09-16, all buildiq bugs + 5 missing tutorial features in 4 lanes (`~/memcap-work/bq-lane-1..4`), then tutorial rewrite, for the buildiq demo movie. Merge only on "admin merge #N".

- ✅ [velocity-diagnosis-2026-09-12](project_velocity-diagnosis-2026-09-12.md): DONE 09-12: hydra#659+#660, .github#762+#763, 19 callers, CLAUDE.md order rule, org ruleset 23048096 requires the fast tier (gates + lint/phpcs/phpstan) on development for the 21 core apps. 🔑miner in `~/memcap-work/velocity-miner/`; re-measure verify/edit weekly.

## The 2026-09-19/20 fleet green-up: 21 of 21 (COMPLETE)

Started at 14 of 21 measured green (and the first reading said 9 of 12, because the
sample omitted pipelinq, humaniq and planninq — the app list IS the scope of record).
Ended 21 of 21, verified per repo on the newest COMPLETED non-cancelled `push` run via
the run's jobs API.

**Production bugs found by chasing red CI, none of which CI was looking for:**
- **BPMN import and export were dead on every real instance** (openregister). NC's
  `libxml_set_external_entity_loader(fn () => null)` answers for the PRIMARY document,
  so `DOMDocument::schemaValidate($path)` could not read the vendored XSD. Second
  instance of this class after `MdtoElementCatalogue`.
- **A flow-task IDOR**: `POST /api/flow-tasks` accepted any `objectUuid`, so a user who
  got a 404 reading a case could still put a task on it and on a colleague's work list.
- **shillinq's payment-request and contract panels never rendered** since ~09-18. Server
  half complete throughout; a task was ticked for work that was half done.
- **A dark guard**: `TokenGrantValidator`, 11 green tests, no call site, its own
  `tasks.md` 4.1 unchecked → openregister#4004. Third of this shape in a day.

**Instrument failures that produced confident wrong answers** (all now in [[hub_ci-lies]]
or their own entries): a run `conclusion: skipped` reading as green; a job `null`
conclusion reported as success; a job-log fetch returning ANOTHER REPO'S log; the
vendored hydra-gates v1.16.1 not knowing `@e2e` while CI runs `main`; pdepend caching a
pre-refactor file WITHIN one lane; phpstan's result cache repeating fixed errors;
gate-16 blind to a `@spec` above a multi-line attribute; gate-47 reporting NOT
APPLICABLE where a reader sees green.

🔑 **The habit that paid every time: keep a CONTROL.** An empty phpmd log looks exactly
like a skipped run, so lanes proved green by re-running the same binary with
`CyclomaticComplexity reportLevel=1` and getting 6877 findings. The clock-coupling
diagnosis was settled by varying ONLY `date.timezone` on an unchanged commit.

🔑 **Two baselines went DOWN** (dossiq schema-l10n 2969 → 0, pipelinq 2111 → 0). A
baseline that only rises is how debt becomes permanent.

## Moved from MEMORY.md on 2026-09-27 (verbatim, both complete)
- [arcade-contributor-week](project_arcade-contributor-week-2026-09.md): ✅ LIVE 09-19: 16 mini-games on conduction.nl, each behind its own `HiddenGame` unlock, + `/arcade` giveaway, closes 09-25 17:00. 🔑`themeConfig.minigamesRoster` is the source of truth for the counts.
- [connection-registry](project_connection-registry-programme.md): ✅ DONE 09-16: 12 adopters on integriq `app_connection` (NOT `connection`), 9 contract amendments, all 15 apps on nextcloud-vue 3.2.0 built-in formatters. Follow-ups keepiq#707, shillinq#1632.

## Moved from MEMORY.md 2026-09-27 (index over budget)

- [openregister-dark-suites](project_openregister-dark-suites-programme.md): 🚧 green ~2,024 never-run tests THEN gate (Ruben 09-11). Baseline 1,258 pass; 6 waves; data in `~/memcap-work/suites-results/`.

## Moved from MEMORY.md 2026-09-28 (index over budget)
- [decidiq-debt-programme](project_decidiq-debt-programme.md): 🚧 decidiq#1277, all debt + 920 E2E scenarios + copy in 26 languages, then the fleet. ⏰gate 23 BLOCKS 10-03.

## Moved from MEMORY.md on 2026-09-28 (router over budget)
- [connext-films](project_connext-films.md): ConNext film FINAL (main 75f4f80); Pipelinq next, not started.
- [dossiq-flow-node-relocation](project_dossiq-flow-node-relocation.md): ✅ 09-28 all merged (dossiq#3172/#3180, OR#4120, filinq#1224, decidiq#1425); setStatus kept; webhooks via integriq SourceRequestedEvent (integriq#2246, dossiq#3183). 🔑TMPDIR outside the clone.
- fleet-parity-programme: ✅ 09-27 wave 5 + fix wave DONE (45 issues closed in 60 PRs, red-then-green tests); learniq#983 CLOSED (7 PRs #1002-#1016; or#4074 self-loops + or#4075 slug contract still OPEN, listeners dark by default), planninq +4 timetabling competitors DONE #665 (mi#188, 18 issues, corr-7 #669, or#4078 security, learniq#1046→#1048 DONE; plan doc rev 33 current; index rerun mi#190 DONE; pending: live PUT check; gap rows→OpenSpec = openspec-pass), hermiq clone PIDs, 3 classifier-blocked edits, corrections 6, gate flip → [doc-ledger](reference_fleet-parity-doc-ledger.md).

## Moved out of the MEMORY.md index 2026-10-01
- [portal-edit](project_portal-edit-programme.md): ✅ 30 Sep portaliq in-place portal editing, 6 PRs merged (#945 #953 #954 #958 #960 #961); verify.sh + live-*.mjs in `~/memcap-work/portal-edit/`; 4 WSL OOM restarts from parallel builds.
- [openspec-pass](project_openspec-pass.md): ✅ 28 Sep ALL 21 lanes DONE (56 PRs, 611 changes, ~2,225 rows decided; ~75 issues filed); 13 sibling-rows PRs MERGED by me on Ruben's word 28 Sep; ALL closing passes DONE 28 Sep 09:00 (corr-8 15 PRs, corr-9 13 PRs, owner-moves 11 PRs, mi#191-#194, ~95 issues); skills fold hydra#713 DONE; plan doc rev 35 CURRENT (28 Sep 23:45); for Ruben: approval stand-in issue text, PLATFORM-POLICY lesson 20, planninq#685, C: disk, build-order decision.

## Moved out of the MEMORY.md index 2026-10-02
- [fix-wave-2](project_fix-wave-2.md): ⏸ 28 Sep 23:30 WEEKLY LIMIT (resets 29 Sep 13:00): 102 issues closed, live pass 3 batches done (7 live bugs found, 4 fixed); RESUME: openregister #4161 #4162 #4163 from `fix2/livefix/openregister/STATE.md` (wip branch pushed), then plan doc rev 35, then delete fix2 clone dirs. Decisions for Ruben listed in the file.

## keepiq passkeys (2 Oct 2026, done)
keepiq passkeys: ✅ 02 Oct vault unlock live-verified on development b9ceb7af (#744 via #904, #899, #923); ledger `~/memcap-work/passkeys/STATE.md`; extension provider untested (no release, #756). 🔑sqlite + OR magic tables breaks app upgrades (openregister#4259).
Live method: CDP virtual WebAuthn authenticators with `hasPrf: true`, one per passkey, presence toggled to pick who answers, a fresh tab so no stale authenticator joins in. See [[a-live-control-can-pass-on-a-cached-bundle]].
- [site-parity](project_site-parity-programme.md): ✅ 02 Oct React /portal ported to Vue /site and RETIRED (302), thematiq (EXAMPLE) school themes, learniq parent portal on /site; ledger `~/memcap-work/site-parity/STATE.md`.
- [woo-journey](project_woo-journey-programme.md): ✅ 02 Oct Woo flow J1-J6 built, e2e green, 19 PRs merged, 7 films (J1-J7 on /site incl. grid design) in artifact AjZiKmV3yinM7FsURnwj3X. 🔑filming found 5 missing screens + empty inbox the API e2e passed.
- tq-varcov: ✅ 02 Oct thematiq covers every Nextcloud variable (111 theme + 453 internal/--cn-*), runtime files in appdata, editor at scale; #803 #811 #821 #829 #856 #863; ledger `~/memcap-work/tq-varcov/STATE.md`.
- keepiq-issues: ✅ 04 Oct every keepiq issue closed (~60 PRs; 3 live lanes found ~20 real defects); open for Ruben: #1040 store listings, #1041 Terraform registries (his accounts). Ledger `~/memcap-work/keepiq-issues/STATE.md`.

## Moved from MEMORY.md on 2026-10-07
- [thematiq-issues](project_thematiq-issue-programme.md): ✅ 05 Oct ZERO open issues; 4 design systems live-checked on NC35 (La Frankendesk, Summer Breeze, high contrast, La Suite/Cunningham), dark generator v9; beta == development (f6bdfd2d). 🔑GitHub SECURITY updates always target the default branch (config can't fix); main now runs development's sync-tokens.yml (#1071). Ledger `~/memcap-work/issues-thematiq/STATE.md`.
- [optout-programme](project_optout-and-service-account-programme.md): ✅ 08 Oct opt-out-before-send fleet-wide, service accounts for all no-session writes, Berichtenbox client (Logius TAH 1.6.4), DSO single intake. Open: Logius aansluiting (Ruben).

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (240)

- [[finish-apps-one-at-a-time]]: Ruben (24 Nov 2026): finish apps one at a time, truly finished (built, live-verified, archived, pixel, speed), order thematiq, launchpad, dossiq, pipelinq, portaliq, then shillinq/learniq/planninq; plan in FINISH-ORDER.md on the openregister state branch.
- [[finish-one-app-at-a-time-merge-prs-first]]: Ruben 19 Nov 2026: finish apps one at a time (thematiq + launchpad, then dossiq, then the rest); per app merge the open PRs first, build second
- [[kpi-cards-open-their-own-dashboard]]: Conduction main dashboard - each KPI card opens its own dashboard; the main dashboard never repeats that dashboard's widgets (no environments or leads widget); total in green, problem count smaller in red
- [[screens-go-to-identity-for-review]]: Ruben reviews every design on identity.conduction.nl/screens, so a design-system board PR is merged to main (which deploys it) as soon as it hands back, before asking for his review
- [[abstract-widget-system-adr041-2026-06-19]]: Abstract configurable dashboard-widget system (ADR-041) — 8-phase build; library phases 1-6-core DONE+tested+committed, fleet rollout via workflow
- [[admin-settings-uniformity-2026-06-21]]: Fleet-wide admin settings page uniformity via shared CnAdminSettingsShell — in progress
- [[adr045-mdm-surface-to-openregister]]: ADR-045 program — move pipelinq's whole MDM/data-governance surface into OpenRegister as a generic register/schema capability
- [[adr047-avg-dsar-to-openregister]]: ADR-047 program — move pipelinq's citizen AVG/DSAR case workflow into OpenRegister as a generic, config-driven subsystem (jurisdiction-as-data)
- [[adr049-widgets-as-config]]: ADR-049 widgets-as-config program — custom-widget ratchet + declarative list/stats vocabulary; chain status, PRs, issues
- [[ai-chat-companion-end-to-end]]: All four PRs landed; real LLM round-trip works in decidesk via Playwright. Architecture from hydra ADR-034 fully exercised.
- [[ai-companion-fleet-rollout]]: 2026-05-12 — 8 MVP issues filed + 6 per-app IMcpToolProvider skeleton PRs opened; OR#1466 orchestrator still pre-merge with red PHPUnit.
- [[app-chrome-seven-items]]: ADR-114's seven-item bottom-left chrome, complete and gate-enforced across the fleet
- [[app-versions-market-deepdive-2026-07-23]]: App Versions (app_versions) market deepdive 2026-07-23/24 — research logged to spectr register 2444, 10 ff specs built+merged+archived, 2 defects caught by live verification
- [[apphost-declarative-apps-2026-06-12]]: AppHost programme — 22 chained OpenSpecs authored (hydra ADR-040 → OR engine+boilerplate → 16 apps + 2 demo); declarative observability via manifest block; key per-app findings
- [[appstore-audit-2026-07-07]]: Nextcloud App Store fleet audit 2026-07-07 — 17 published/14 not; 16 fix PRs opened (icons/codeberg-links/real-screenshots). Store only refreshes on new release.
- [[arcade-contributor-week-2026-09]]: The conduction.nl mini-game arcade and the Contributor Week beer giveaway, sixteen games live since 2026-09-19; where the games live, how each one is hidden, and what carries them.
- [[branch-consolidation-2026-05]]: 2026-05-13 consolidated scattered WIP onto development for 9 apps; notes the gotchas hit (orphaned histories, www-data ownership, dev-env quirks)
- [[build-all-programme]]: Ruben's goal of 28 Sep 2026 21:40: decide the undecided parity rows, specify the yeses, then build, test and merge every specified change fleet-wide; lane register and resume recipe
- [[buildiq-demo-fix-round]]: 2026-09-16: Ruben wants everything broken in buildiq fixed (bugs + missing tutorial features) before recording a buildiq demo movie; four lanes in ~/memcap-work/bq-lane-1..4, tutorials rewritten after
- [[case-flow-and-object-attribution]]: The dossiq case flow with human steps, and OpenRegister's run/node/step attribution on every audit row — what shipped 2026-08-28 and what is still owed
- [[cnappnav-primary-action-or-conversion]]: CnAppNav primary-action slot + openregister nav-only manifest conversion — cross-repo PR chain pending nc-vue publish
- [[commonground-checker-fork]]: Hugo ter Doest's CommonGroundChecker (+Backend) forked to rubenvdlinde; gate 122 vendored as a Maintainability (ISO 25010) criterion with 1-5 stars per criterion, branch feat/maintainability-stars, clones in ~/cgc (11 Nov 2026)
- [[conduction-nl-traffic-measurement-is-wired-through-two-switches]]: www.conduction.nl page views are measured by portaliq on cloud.conduction.nl since 2026-09-22; it needs BOTH the site build variables and the portal's traffic.enabled, the slug ConductionNl is case-sensitive, and the report lives at /apps/portaliq/traffic.
- [[connection-registry-programme]]: Fleet-wide Integrations page on integriq's app_connection registry (started 2026-09-14): contract, merged PRs, amendments, adoption waves and open decisions
- [[connext-demo-environments]]: The 2026-08-28 programme giving every fleet app a one-file demo environment, a setup page and an academy tutorial
- [[connext-films]]: ConNext brand film + per-app films (Pipelinq, Learniq first), built in code in design-system preview/films; state, decisions, where everything lives (started 2026-09-27)
- [[credential-broker-fleet-migration-2026-07-12]]: Fleet-wide migration of app-held secrets onto OpenRegister's credential broker — status, merged PRs, and the four classes that still cannot be brokered
- [[credential-broker]]: OpenRegister credential-broker capability — apps call external providers via OR without ever holding the secret; 3-spec chain, config head shipped
- [[data-pipeline-tutorial-chain]]: Academy data-pipeline tutorial chain (OpenRegister→OpenConnector→OpenCatalogi) + Woo capstone — slugs, shared register, build gotchas
- [[dbal-virtual-registers-2026-07-09]]: OR external DBs as read-only virtual registers via Doctrine DBAL — built+verified on worktree branch, NOT pushed/merged; gate-46 whack-a-mole gotcha
- [[decidesk-back-to-six]]: Decidesk IA + domain-model refactor programme (2026-08-19) — collapse 44-entry nav to 6 clusters, model unification, boundary moves; executed via sonnet FF subagents + opsx, judged by main agent
- [[decidesk-decision-model-refactor-2026-06-14]]: Decidesk semantic-model refactor — Cycle-1 (5 changes) DONE on a branch; Cycle-2 (route/stages/methods) pending
- [[decidesk-market-gap-deepdive-2026-07-16]]: Decidesk market deep-dive → 6 gap changes landed on development (GitHub+Codeberg); spectr rows under deepdive-2026-07-16-decidesk-*
- [[decidiq-debt-programme]]: Programme started 2026-09-11 to clear all decidiq debt, cover all 920 uncovered scenarios with Playwright E2E, rewrite copy in all languages, then repeat for the fleet; tracked in decidiq#1277
- [[decidiq-example-sets]]: Decidiq stopped planting 334 unchosen objects on install; the wizard now asks which of four example sets to load. Chain link 1 of a programme to de-domain the app.
- [[deck-component-library-2026-06-14]]: Conduction design-system slide-deck component library (cn-deck) + a client deck folded in as example + .odp
- [[dedup-marker-drift-resolution-2026-07-05]]: Cross-app dedup/#267 + procest#155 resolved as false-positives; real fix was x-schema-org marker drift; nc-vue publish healthy at beta.151
- [[demo-movie-pipeline]]: Demo movies of the workspace-demo setups are remade with `./demo movie <name>`: scenes and captions in movies/<name>/, the Fable caption card (variant C, hex + arrow), Conduction opening/closing with sound; traps in prep, closing app name and video size
- [[deskdesk-planix-are-tutorials]]: DeskDesk and Planix are academy tutorials, not standalone register apps — don't list them in apps-catalog.js or /connext/ workspace apps
- [[detail-page-fleet-redesign-2026-07-07]]: Fleet-wide detail-page redesign (14 apps): purposeful config.widgets per schema, sidebar=audit-only; audit-tab component form doesn't resolve — use widgets:[{type:\"audit\"}]
- [[docusaurus-preset-fleet-v3]]: Current canonical version of @conduction/docusaurus-preset across the fleet (supersedes the 2026-05-13 ^2.6.1 snapshot)
- [[doriath-credential-leaf]]: ONE credential system = OR broker; Doriath becomes the custody leaf; 4-repo change chain (OR, doriath, openconnector, spectr); spectr/doffin = proving ground
- [[doriath-market-deepdive-spec-wave-2026-07-16]]: Doriath competitive deep-dive logged to Spectr + 8 market-gap ff specs merged to development on BOTH GitHub and Codeberg; dual-remote history gotcha
- [[dossiq-debt-to-zero]]: dossiq annotation debt cleared to zero 2026-09-04 (eslint 823→0, phpcs 435→0) and the demo-data path fixed end to end; four defects found by doing it
- [[dossiq-demo-and-silent-defects]]: The 2026-09-03 dossiq demo work — a seeded caseload plus seven silent defects behind the empty screens, all merged to development.
- [[dossiq-flow-node-relocation]]: 2026-09-28 programme moving dossiq's generic flow nodes to their owners (OR, filinq, decidiq); DONE, all five PRs merged; open follow-ups are webhooks and a live run
- [[dossiq-r20-lane-programme-ledgers-and-window-mechanics]]: How the 23 to 24 Oct 2026 dossiq board-match programme (lanes DQ-L1..L10, DQ-ADMIN, DQ-DATA, REINT, FIN, RULES, CONTACT, TOOL) was ledgered, batched and deployed; where the ledgers live and the rules every lane followed.
- [[environments-programme]]: 12 Dec 2026 programme: cloud.conduction.nl (AIO, stays) with new dashboard + mijn.conduction.nl/mijn.commonground.nu portals on ONE instance, static commonground.nu, dawo/vng/proxy/officeeu.commonground.nu demos, Zuiddrecht on Argo, credentials via keepiq; ledger ~/memcap-work/environments/STATE.md
- [[feature-branch-model]]: Ruben 14 Dec 2026: work lands on feature branches, never straight on main; main only takes feature/*, hotfix/*, dependabot/* (and release/v*); big streams share one branch; daily green promotion; no more squash merges
- [[features-json-done-canon-2026-06-18]]: docs/features.json pipeline + done-status canon switch + fleet push gotchas (2026-06-18)
- [[federated-config-sharing]]: Fleet-wide federated configuration sharing over GitHub — one OpenRegister standard all apps consume; built with flows + registers/schemas consumers
- [[fix-wave-2]]: Fix wave 2 launched 2026-09-28 ~10:45 on the ~95 defects the OpenSpec-pass issue lanes filed, security first, seven Opus lanes, brief at ~/memcap-work/openspec-pass/fix-brief-2.md
- [[fleet-behavioral-ui-coverage-2026-06-09]]: Fleet-wide BEHAVIORAL UI e2e audit (not annotation coverage): all 15 apps page-by-page tested via live Playwright, ~50+ real bugs found, 10 apps fixed, committed local-only
- [[fleet-beta-checkup-2026-08-20]]: 2026-08-20 evening: all 18 core apps synced development→beta and beta-released to the app store for a fleet-wide checkup; four independent release blockers found, each of which the error message misattributed
- [[fleet-branch-consolidation-2026-07-10]]: Fleet-wide branch/worktree consolidation: ~290 branches deleted, 28 repos merged to development/main/beta via direct push; parked items + repo glitches + what NOT to resurrect
- [[fleet-capability-spec-closing-round-2026-11]]: Ruben's 11-13 Nov 2026 drive to spec and draw every capability of the 20 fleet apps: 4,244 rows from 15% to 100% strict-recorded refs, 3,686 UI rows on a live board; strict measure, audits, backlog and ledgers in ~/memcap-work/build-all/coverage/
- [[fleet-ci-queue-saturation-2026-08-27]]: The fleet's slow CI was queue saturation against a 60-job Team ceiling, not slow checks — plus the branch protection that does not exist
- [[fleet-cicd-truthfulness-programme]]: The 2026-08-05/06 overnight programme that made the 16-app Nextcloud fleet's CI truthful — final state, what remains, and the decisions waiting for Ruben
- [[fleet-consolidation-2026-09-14]]: Fleet consolidation of 14-15 Sep 2026: every local checkout, worktree, stash and branch checked against development; 36 PRs merged, verdicts in ~/consolidation-audit-0914/, closed PRs treated as decided
- [[fleet-consolidation-complete-2026-06-13]]: 2026-06-13 fleet consolidation DONE — all 16 apps' PR/worktree work tested-green + merged to development; old orchestration killed; force-push guard deployed
- [[fleet-deliver-and-footer-nav-2026-06-12]]: 2026-06-12 fleet code-to-development sweep (13 PRs, all merged) + CnAppNav footer-slot fix verified on 14 apps; Codeberg throttle/stuck-checker recipes; openbuild local-lib version gate
- [[fleet-dependency-debt-clearance-2026-08-21]]: The overnight pass that cleared the fleet's stuck dependency majors and three fleet-wide gate breakages
- [[fleet-drift-sweep-2026-07-26]]: Fleet-wide drift sweep (22 apps) — 9 new ADRs 066-074, generic-service changes, e2e coverage baseline + false-green purge
- [[fleet-feature-reeval-2026-06-11]]: Fleet feature re-evaluation results + product decisions (unified search = OR-central; openconnector requires OR) + 14 authored changes
- [[fleet-gate-drift-routine]]: RESOLVED 2026-08-22 — the Friday fleet routine RUNS; a red drift-sweep means real app drift, not breakage. It is the fleet compliance lever: ship a gate to .github and the sweep names the failing apps.
- [[fleet-hydra-gates-sweep]]: 2026-05-26 fleet-wide hydra-gates security+quality sweep — Bucket A merged, Bucket B issues filed
- [[fleet-i18n-5lang-2026-06-12]]: Fleet i18n program adding nl/de/fr/es/it to 11 core apps; 5 done, 6 blocked on spend limit
- [[fleet-moves-to-php-8-4]]: 16 Dec 2026: Ruben decided the whole Conduction fleet (20 apps) raises its minimum PHP from 8.3 to 8.4 at once; lanes php84-<app> + php84-ci
- [[fleet-notification-rollout]]: Fleet-wide plan to give each Conduction app schema-declared notifications via the OR engine
- [[fleet-openspec-reconciliation-2026-06-14]]: Fleet-wide OpenSpec reconciliation (the decidesk pattern applied to every Conduction app) + procest/openregister full decidesk-style builds
- [[fleet-opsx-apply-archive-marathon]]: 2026-05-31 ongoing marathon — opsx apply/verify/archive every open spec across all Conduction repos via worktree subagents + Codeberg PRs
- [[fleet-pr-backlog-2026-08-24]]: 2026-08-24 fleet PR sweep — 305 open PRs to 91; what merged, what is blocked and on what
- [[fleet-schema-title-i18n-2026-07-25]]: Fleet-wide fix: schema property TITLES authored English + translated at display layer via nc-vue cnTranslate; NOT an OR metadata-i18n system
- [[fleet-secure-and-reconcile-2026-06-08]]: Fleet code-safety audit: a lot of recent work was local-only/uncommitted; secured to Codeberg secure/wip-2026-06-08, reconcile-to-development pending
- [[fleet-sig-five-star-programme]]: 1 Nov 2026 Ruben's standing order while away - all Conduction fleet apps to 5 stars on Sigrid, worked in sets of 4, rolling lanes; plan, ledger and rules files
- [[fleet-simplicity-refactor-2026-06-15]]: Fleet-wide IA/simplicity refactor — 14 OpenSpec changes across decidesk/softwarecatalog/scholiq/pipelinq/procest, all implemented+merged+archived to development
- [[fleet-spec-coverage-zero]]: Fleet-wide spec-coverage drive to 0 uncovered methods (Hydra gate-16); strict minimal-exclude policy; 3 production PRs pending review
- [[fleet-sweep-4dim-2026-07-07]]: 2026-07-07 four-dimension fleet sweep (perf/bundle, test-reality, a11y, i18n) — ~56 OpenSpec changes across 19 apps + nc-vue, hydra ADR-057..061; report apps-extra/FLEET-SWEEP-4DIM-2026-07-07.md
- [[fleet-web-analytics-programme]]: Web analytics / tracking-as-a-service programme (portaliq collector, Matomo competitor): decisions, the build log of all five phases (merged 2026-09-04/05), rigs and known limits
- [[flow-definition-versioning]]: OpenRegister flow definitions are versioned; every run is pinned to the version it started on (ADR-098 Decision 6)
- [[flow-native-sync-open-work]]: flow-native-synchronization — CLOSED OUT 2026-08-23
- [[flow-trigger-cutover-blocked]]: The flow trigger COLUMNS→NODES cutover SHIPPED as nodes-first with a column fallback; the 4 "unconvertible" flows turned out to be empty scratch — I had judged them by their columns without opening them
- [[forgejo-publiccode-issue]]: Ruben filed Forgejo issue #15466 (2026-12-01) asking for publiccode.yml findability; Forgejo's AI Agreement means every reply and PR must be human-written
- [[gate19-e2e-coverage-rollout]]: Gate-19 Playwright e2e spec-coverage system + fleet rollout status (2026-05-27)
- [[gate19-honest-coverage-program]]: Overnight program driving all 13 non-ExApp apps to honest 100% gate-19 e2e (real UI tests, not exclude-padding)
- [[generic-object-linking-concept]]: Ruben's 30 Nov 2026 decisions for a generic cross-app object-linking concept (Tables, Mail, Deck, OpenRegister): revive and extend Nextcloud's Projects API, prototype inside Tables, Mail upstream, dossiq case prototype.
- [[github-intelligence-pipeline]]: Full pipeline from competitor GitHub issues to Conduction app specs — scripts, schema, token rotation, DON register sync
- [[github-to-codeberg-migration]]: 2026-05-29 GitHub→Codeberg repo migration; in-content reference retargeting state + remaining work
- [[hermiq-flow-graph-builder-2026-07-23]]: Research + design — bring the visual flow/graph builder to hermiq (agent graphs on NC events, results back to OR). Brief artifact published 2026-07-23.
- [[hermiq-nextcloud-hermes-port]]: Hermiq = Nextcloud/OpenRegister port of NousResearch Hermes agent; Specter concept done (GO), source-level port plan done, ADR-001 Option C+ (thin app)
- [[hermiq-research-and-gap-build-2026-07-12]]: Hermiq deep research (Specter 9-phase, logged to intelligence DB) + 6 new gap specs + build wave — status and key market findings
- [[hermiq-review-2026-09-06]]: The hermiq completeness/abstraction/usefulness review of 2026-09-06, what it fixed (PR 772, merged), and the eight findings recorded but deliberately not fixed.
- [[hermiq-skill-maturity-self-learning]]: ADR-068 + 5-phase plan to port the L1-L7 skill maturity framework and L6 self-learning loop onto hermiq's agentskill objects
- [[hrmq-refactor-programme]]: The hrmq IA/access/tenancy refactoring programme started 2026-08-19 — scope, the decisions already taken, the branch layout, and the subagent workflow being used
- [[human-workflows-on-or-flow]]: ADR-098 human tasks on OR Flow: BUILT AND PROVEN 2026-09-02: 46 PRs merged, dossiq case flow runs end to end (9/9 live journeys, closed case with document). Open: dossiq-decisions-to-decidiq + flow-decision-tables (Ruben directives). See dated sections
- [[hydra-adr-iteration]]: ADR-004/005/008/015 evolved through pipeline testing — patterns extracted from 77 review findings across 5 PRs
- [[hydra-adrs-compacted-into-fifteen-thematic-adrs]]: ADR compaction programme (Ruben, 30 Nov 2026): 116 hydra ADRs become 15 thematic ones, ADR-126 to ADR-140, tracked in hydra#801; only ADR-126 is merged, the rest and about 40 gate PRs wait on team review
- [[hydra-as-openbuild-app-with-hermiq-leaves]]: 2026-07-26 investigation — hydra is bash+Docker+claude-CLI (not an NC app); feasible path = OpenBuild console app over a hydra OR register + hermiq leaves; execution plane stays on host
- [[hydra-chain-deferred-work]]: Session ledger 2026-07-27 — deferred work from the hydra-console 4-change chain, to pick up at end of session or next session
- [[hydra-next-features]]: Two pipeline extensions identified during Shillinq testing — codebase scanning and bidirectional issue↔spec flow
- [[hydra-on-nextcloud-assistant-upstream-and-build-pipeline]]: Programme from 2026-09-22/24: put hydra and hermiq on top of Nextcloud Assistant (NC 35) after talks at #nextcloudconf26 about moving OpenBuild into Nextcloud; built a working OpenRegister-flow spec builder and a 13-step issue-to-draft-PR pipeline on planninq, and drafted 19 upstream issues and PRs that are NOT posted
- [[hydra-on-the-claude-cloud-stack]]: Plan (13 Dec 2026, parked until after 20 Dec): Hydra's issue-label pipeline moves from OpenRegister flows and local containers to the cloud worker pool; pilot lane and plan are written on sig-pipeline/state
- [[hydra-testing]]: Complete Hydra pipeline with 20 improvements — testing against Planix, all features implemented
- [[ia-placement-system]]: app_specs has placement_type/parent/rationale/source columns capturing Information Architecture (TOP_MENU/SUB_PAGE/DETAIL_TAB/WIDGET/ACTION/SETTING/INFRA/CROSS_APP/META). Briefs auto-inject a 'Placement & Information Architecture' section that builders MUST respect.
- [[in-flight-2026-08-30-ci-stall]]: Five PRs left open 2026-08-30 when GitHub Actions stalled org-wide (0 running, 96+ queued, jobs cancelling after ~54 min). What each one is, what to do when runners recover, and which red marks are phantoms.
- [[integration-registry-end-to-end]]: Pluggable integration registry (ADR-019) demonstrated end-to-end via decidesk; PRs + the OpenConnector blocker
- [[journeydoc-rollout]]: Journeydoc (ADR-030 capture-driven docs) being rolled out fleet-wide; nextcloud-app-template lacks a default Docusaurus site (the green-field gap)
- [[kcc-schemaorg-consolidation-2026-07-12]]: Procest's Dutch KCC model is a DUPLICATE of pipelinq's schema.org one — and violates pipelinq's own ADR-001. 5-spec chain; spec 1 merged as pipelinq PR #375 (awaiting CI).
- [[keepiq-browser-extension-and-mobile-apps]]: keepiq browser extension (keepiq/browser-extension) and native iOS/Android apps (keepiq/mobile, KMP core): built and merged 2-8 Oct 2026, Android preview APKs released, what still waits on Ruben
- [[kvk-demo-programme]]: KvK demo (30 Nov 2026): separate local docker stack with KVK house style (permission for a hackathon), KvK tokens verbatim, Fable boards, KvK case types as dossiq config; ledger ~/memcap-work/kvk-demo/STATE.md
- [[launchpad-demo-seed-of-the-boards]]: launchpad boards are seeded by occ launchpad:demo:load (PR #1564); a default-group dashboard hides the first-visit page, tile colours must be hex, dashboard URLs are by slug
- [[launchpad-feature-audit-2026-07-10]]: LaunchPad full-feature Playwright audit 2026-07-10 — 3 real bugs fixed (nc-widget blank cards, NL icon 404, role-table 500), doc-drift catalogued, website tutorial created
- [[launchpad-is-the-fleets-only-single-surface-app]]: launchpad has no vue-router and does not root on CnAppRoot, so it declares nine manifest pages and serves one; the tier-3 change that would fix it is now filed
- [[launchpad-start-page-lpvandaag-fits-one-screen]]: Ruben, 22 Oct 2026: the launchpad start page fills one screen with nothing below the fold, app tiles and one Meer menu; board launchpad/LpVandaag is drawn, launchpad #885 was still open on 4 Nov 2026
- [[launchpad-thin-offload-2026-06-21]]: launchpad src/ thinning — offload generic dashboard/widget infra to nc-vue so any app can embed dashboards; Phase 1+2 done, Phase 3+4 remain
- [[layered-versioned-app-deltas-2026-06-21]]: OpenBuild OpenSpec change for per-user manifest deltas (base→admin→user) + manifest/register detail widgets
- [[leaf-and-datagathering-spec-wave-2026-07-25]]: 2026-07-25 spec wave — apps-as-leaves registration + hermiq-as-agent-leaf + OpenConnector native data gathering (3 OpenSpec proposal PRs, unmerged, for review)
- [[leaf-migration-program]]: Fleet-wide ADR-022 'integrate, don't build' leaf-migration program — apps consume OpenRegister integration leaves instead of rebuilding NC-app features; 24 applies queued for Hydra
- [[learniq-default-tenant-is-a-fixed-uuid]]: Ruben's option A (2026-09-29): learniq's fallback tenant is the fixed uuid 00000000-0000-4000-8000-000000000000, not the Nextcloud instance id, with a per-user binding that wins
- [[learniq-demo-dates-shift-to-the-load-week]]: Ruben chose (about 2026-10-08) that occ learniq:example-set:load shifts every demo date so Monday 5 Oct 2026 lands on the Monday of the load's week, so today views are never empty
- [[learniq-po-parent-portal-flows]]: Learniq primary-school (po) teacher-parent portal flows, 2026-09-30 to 10-05: Ruben's requirements, the five recorded flows, instances :8090/:8091 and their lock, movie artifacts and open items
- [[local-llm-ollama-hermes]]: Local LLM stack (Ollama + Hermes Agent on qwen3.5:4b) built 2026-08-22 — working, plus the four gotchas and why FreeToken is parked
- [[locked-object-warning]]: Detail page template should show warning when object is locked — investigate OpenRegister lock mechanism and add UI
- [[mail-demo-reinstated-2026-06-12]]: Mail demo (GreenMail + OR mail sidebar) reinstated 2026-06-12 + new mailObjectTemplate create-from-email feature (lead/invoice) — WORK UNCOMMITTED in 4 repos
- [[manifest-delta-merge-flex-columns-2026-06-17]]: nc-vue manifest delta-merge engine + flexible per-slot grid columns; foundation for OpenBuilt baseRef+delta. Specs in 3 repos, nc-vue code IMPLEMENTED+green, uncommitted.
- [[manifest-fleet-audit-2026-07-06]]: Fleet manifest compliance + manifest-system audit results (2026-07-06) — findings, bug, and ranked improvement program
- [[manifest-tier4-fleet-rollout]]: Tier-4 ADR-024 app-manifest migration recipe + per-app status (shillinq, larpingapp, decidesk, procest, pipelinq, scholiq)
- [[mcp-platform-and-vng-wave-2026-07-12]]: ADR-063 MCP-as-platform-abstraction + VNG-via-openconnector: FULLY BUILT + MERGED 2026-07-13. What shipped, the McpProviderBridge hint-drop bug, and the remaining follow-ups
- [[nc34-clean-install-validation-2026-06-15]]: Clean NC34 install + beta apps + weather integration validation; 3 openconnector bugs found
- [[ncvue-cards-widgets-grid-2026-06-14]]: nextcloud-vue Cards-vs-Widgets families + default-page rework + unified responsive grid — DELIVERED to development; racing-reset survival recipe
- [[ncvue-dependency-install-actions-2026-07-10]]: nc-vue hard/soft dependency model + in-place install/enable — MERGED to beta (#144); NC34 app-enable API gotchas; follow-up
- [[ncvue-icon-picker-markdown-wysiwyg-2026-07-08]]: OpenSpec change enriching nextcloud-vue CnIconPicker (multi-source) + CnMarkdownEditor (Toast UI WYSIWYG), ported from OpenCatalogi
- [[ncvue-list-view-and-folder-sidebar]]: nc-vue gained a CnIndexPage list view (CnObjectList/CnObjectRow), a source-agnostic CnFolderSidebar/CnFolderTree, and an actions-bar sort dropdown — proven in Doriath secrets-lab/applications-lab sandboxes
- [[ncvue-related-widget-note-and-tab-title-2026-07-12]]: 2026-07-12 — CnRelatedObjectsWidget: Add-footer notes never saved, and a lone tab duplicated the card title. Both fixed + live-verified; nc-vue PR #163 open.
- [[nextcloud-openproject-connect-film]]: 6 Dec 2026: Conduction and OpenProject have an AGREED partnership to build Nextcloud x OpenProject integrations (mail linked to work packages, Deck cards from mail); a 'what could be' film shows them as if built, behind a new Connect intro; Fable designs first.
- [[nextcloud-tables-gets-federated-stores-after-buildiq-parity]]: Ruben, 1 Dec 2026: once buildiq's features are done in Nextcloud Tables, Tables must support federated stores: find, install and publish apps through GitHub, GitLab and Forgejo, plus the same mechanism for stores inside apps
- [[npm-release-reusable-workflow-migration]]: Migrating Conduction npm-publishing repos (nextcloud-vue, docusaurus-preset) onto the shared reusable Forgejo release-npm workflow on Codeberg
- [[one-queue-is-a-filter-not-a-record]]: 2026-09-04 — pipelinq's queue records retired and dossiq given a Queue page; both apps now express \"waiting for someone\" as a filter, not an entity
- [[openbuild-feature-test-sweep-2026-07-10]]: In-progress /goal: Playwright-test every OpenBuild feature vs the build-a-nextcloud-app tutorial, fix breakages, update tutorial. Findings + scope (openbuild vs nc-vue) so far.
- [[openbuild-gap-analysis-and-feature-wave-2026-07-11]]: OpenBuild market deep-dive (2026-07-11) logged to spectr; all 8 gap-closing OpenSpec changes built, archived and MERGED (openbuild dev + nc-vue beta.173)
- [[openbuild-github-shop-and-sync]]: OpenBuild GitHub shop + publish/pull round-trip — built, live-verified with a real PAT, 3 PRs open to development (2026-07-09)
- [[openbuild-publish-nav-and-editor-reactivity-2026-07-11]]: OpenBuild publish/nav fixes + nc-vue in-app-editor reactivity fix (add-widget invisible) — code in repos UNCOMMITTED, live-deployed to :8080
- [[openbuild-wizard-icon-picker-2026-07-09]]: OpenBuild create-app wizard icon = CnIconPicker (MDI + full CC0 OpenGemeenten) synthesizing light/dark app-icon SVGs, uploaded post-create. Live-verified; NOT committed.
- [[openbuilt-app-assets-or-files]]: Pointer to openbuilt ADR-001 — app assets (icons, future files) live as OpenRegister files-attached-to-object, not inline or in a separate file store
- [[openbuilt-chain-decisions]]: Three architectural decisions locked after architect-review surfaced inconsistencies across the OpenBuilt chain — version, i18n style, register model.
- [[openbuilt-status]]: OpenBuilt build status as of 2026-05-12 — what's merged, what's left, dev-container deploy notes
- [[openbuilt-to-openbuild-rename]]: 2026-05-29 the openbuilt app was renamed to openbuild everywhere (code, id, dir, register, Codeberg repo, cross-fleet refs)
- [[opencatalogi-federation-rotterdam-portal]]: OpenCatalogi federation + Rotterdam portal programme — findings and the three PRs it produced (nldesign#363, portaliq#192, opencatalogi#928)
- [[opencatalogi-federation-testbed-2026-06-11]]: Two-instance OpenCatalogi federation testbed (fed1:8081/fed2:8082), SSRF dev-allowlist, getObjects bug fix, magic-mapper @self.published gap
- [[openconnector-immutable-log-engine]]: OpenConnector post-cutover — *_log schemas are immutable but the engine create-then-updates them, causing 405 on every sync/job run
- [[openconnector-market-gap-wave-2026-07-14]]: OpenConnector market-gap wave — research done + 7 ff specs merged (PR
- [[openproject-twin-plugin]]: 12 Oct 2026 OpenProject twin: 23 boards live on /screens (app openproject), a spike that proved the plugin route, and the public repo ConductionNL/openproject-thematiq where the real plugin is built
- [[openregister-dark-suites-programme]]: 🚧 Green openregister's ~2,024 never-run tests (Service/Db/Integration), THEN gate them in CI. Ruben chose 'green then gate' 2026-09-11. Measured baseline, waves, results dir.
- [[openregister-federation-2026-07-10]]: OpenRegister cross-instance federation (OCM) — share registers/schemas/objects between organisations on different Nextcloud instances; live-proxy + write-through + rule-based flow sharing. Two-instance e2e VERIFIED.
- [[openregister-flows-and-mcp-appbuilding]]: Two features built+verified live (uncommitted, network-blocked) — OpenRegister declarative flows (x-openregister-flows) + OpenBuild MCP app-building org-fix/allowlist
- [[openregister-lifecycle-chain]]: openregister x-openregister-lifecycle chain: conditions (#3601) and autoWhen (#3615) are MERGED; lifecycle-graph-enforcement is the remaining link and owns a shipped fail-open gap
- [[openregister-manifest-shell-swap]]: OpenRegister frontend migration onto the nc-vue manifest system (full CnAppRoot shell swap) — state, prior stale spec, and verified gotchas
- [[openregister-review-2026-07-07]]: OpenRegister code/ADR/feature review 2026-07-07 — findings written as 7 ADRs + 12 OpenSpec changes
- [[openspec-pass]]: Fleet OpenSpec pass launched 2026-09-27 on Ruben's word, turning about 1,250 parity gap rows into OpenSpec changes, one product lane per app in batches, briefs and index under ~/memcap-work/openspec-pass/
- [[optout-and-service-account-programme]]: 04-08 Oct 2026 programme: fleet opt-out-before-send, service accounts for every no-session write, Berichtenbox client, DSO single intake; done, with open items for Ruben
- [[or-crud-perf-and-hpb-wave-2026-07-14]]: OpenRegister CRUD-performance + notify_push completion wave — 7 PRs, key bugs found, merge-order notes
- [[pages-editor-datasources-refresh-2026-07-12]]: Pages-editor Register/Schema dropdown went stale (Barn case) — CnAppRoot provide() runs once. Fixed with dataSourcesLoader + stable reactive holder; nc-vue beta.182 published, openbuild rebuilt + live-verified 2026-07-12.
- [[petstore-demo-and-openbuild-tutorial]]: Pet Store rich demo app in OpenBuild + standalone \"Build a Nextcloud app with OpenBuild\" tutorial covering A-H; treat gaps as opsx loops
- [[phase-g-phpcs-gate-zero-2026-06-20]]: 2026-06-20 fleet 'all gates green' campaign — CI runner fix + driving composer phpcs to zero per app; gate semantics + phpcbf/named-arg/ternary recipe
- [[phpmd-quality-debt-cleanup]]: Fleet phpmd/lint debt cleanup — pipelinq 610 findings + OR + hydra gate FP; 3 PRs to development
- [[phpunit-hang-fix]]: Two infinite loops that cause PHPUnit to hang mid-suite in openregister — both fixed in PR #1278 commit 3161496f1
- [[pipeline-optimization]]: Hydra + Specter pipeline improvements identified during Shillinq testing (2026-04-08/09)
- [[pipelinq-admin-settings-to-OR-eval]]: Evaluation + refactor roadmap for moving pipelinq admin-settings sections to OpenRegister / app-detection / Deck
- [[pipelinq-deep-research-build-2026-07-12]]: 2026-07-12 pipelinq market deep-research → 6 evidence-backed OpenSpec changes built + admin-merged to development (incl. shillinq leaf); market position + remaining gaps
- [[pipelinq-review-programme-2026-10]]: Programme from Ruben's 2026-10-06 pipelinq beta review: 37 points plus H1-H3, seven fix rounds through development, beta and cloud.conduction.nl; ledger ~/memcap-work/pipelinq-review/STATE.md, local test instance pqrev-nc on :8099
- [[planninq-owns-the-project-entity]]: 2026-09-04: the project WBS moved pipelinq -> planninq (9 PRs, 4 repos). Planninq owns project/projectPhase/task/timeEntry; pipelinq reads them through a requiredApp widget; shillinq's dangling ProjectAssignment.projectId now resolves.
- [[portal-design-programme]]: Redesign of the learniq and dossiq sites on portaliq /site per visitor persona, plus all NL Design System components as drag-and-drop widgets; ledger, mockup canvas and Ruben's scope answers (2026-10-02)
- [[portal-edit-programme]]: portaliq in-place portal editing at buildiq's level (29-30 Sep 2026): all six PRs merged, state and reusable verify tooling in ~/memcap-work/portal-edit
- [[portal-pages-on-shared-widget-gallery]]: 7 Dec 2026 Ruben: portaliq site AND Mijn pages are edited on launchpad's grid with launchpad's widget gallery made shared in nextcloud-vue (CnWidgetPicker) and CnAddWidgetModal; edit mode opens in place from the buildiq button; a click selects, Add or a double click places.
- [[portaliq-dynamic-ui-engine]]: Portaliq adopts the softwarecatalogus/tilburg-woo schema-driven UI engine so app OR contributions render as rich per-subject client interfaces; ticket prototype proven live.
- [[portaliq-external-portal]]: Portaliq — new shared external portal app (ADR-046); Codeberg repo live, supplier-portal first slice
- [[preset-4.0-wrap-user-presets]]: Open follow-up for @conduction/docusaurus-preset 4.0 — wrap user-supplied presets array to inject DEFAULT_SITEMAP_OPTIONS automatically (currently sites that pass their own presets miss the sitemap lastmod default).
- [[procest-german-federal-demo-2026-07-10]]: Procest curated into an English German-federal (Bundesverwaltung) demo — 4 case types, map, dashboard/nav/UX fixes, feature sweep
- [[procest-leaf-restructure-and-ncvue-publish-block]]: procest 5-move nav restructure DONE+verified; only blocker = stuck nc-vue beta publish gating procest
- [[procest-pipelinq-readiness-2026-07-05]]: 2026-07-05 deep re-audit of procest + pipelinq — product readiness, competitor benchmark, abstraction gaps
- [[procest-visual-flow-builder-2026-07-23]]: Visual drag-and-drop flow builder (n8n-style) for object-CRUD flows — shipped + live on 8080 procest/cases 2026-07-23
- [[procest-wave2-feature-build-2026-07-13]]: Wave-2 market-gap build COMPLETE — all 14 features from the 108-feature research workup merged across procest/nc-vue/openregister/openconnector
- [[procest-wave3-2026-07-14]]: Wave-3 (post-workup) build — 12 PRs merged across procest/nc-vue/OR/openconnector/hermiq; leaf adoption, integrations via openconnector, AI via hermiq
- [[procest-wave4-deferred-tracks-2026-07-14]]: Wave-4 — cleared the deferred backlog: translation adapters in openconnector, WCAG anchored in nc-vue, field-encryption in OR, engines in procest. 12 PRs merged.
- [[procest-wave5-final-gaps-2026-07-16]]: Wave-5 — last capability gaps closed: mTLS unblocks every adapter, command palette + PDF/A-3 + Woo-LLM + federation + StUF. 8 PRs, all verified merged.
- [[product-pages-fleet-rollout]]: 2026-05-13 fleet docs-product-pages-conformance rollout across shillinq, procest, pipelinq, scholiq — canonical layout shipped + deployed
- [[proposals-are-cases]]: dossiq's voorstel/parafering surface was retired 2026-09-04 (PR #1796); a proposal is a case whose case type requires a decision, and the abstraction was already shipped
- [[retrofit-pipeline]]: Three-skill flow for bringing legacy apps under ADR-003's @spec convention via ghost changes; procest is the current testbed
- [[ruben-dossiq-product-decisions-2026-10-23-24]]: Ruben's dossiq product rulings of 23-24 Oct 2026 (Catalogus removed, re-integratie as a saved view, social-domain procedures as case types with Awb 4:13 deadlines, VNG Woo retention, enforced rights table, finance in shillinq); the full log is R20/DECISIONS-FOR-RUBEN.md.
- [[scholiq-activation-and-fixes-2026-06-14]]: Scholiq app activated locally + dashboard/settings/notifications fixes + register-import + slug + seed-data fixes
- [[scholiq-ia-restructure]]: Scholiq nav/IA restructure — 2 Codeberg PRs shipped; spawned hermiq AI-Act + nc-vue AI-companion; AiFeature→hermiq delegation shipped (PR #40)
- [[scholiq-market-gap-wave-2026-07-12]]: Scholiq deep-research → 621 features classified; 3 waves (15+21+2) built+merged+archived across 4 repos (2026-07-12/16)
- [[school-design-programme]]: Four Cunningham-based school theme designs (canvases + logos) to the Zuiddrecht standard; themes get built in thematiq only after Ruben's review
- [[screen-review-programme-2026-10]]: Ruben's screen-by-screen review on identity.conduction.nl/screens (started 2026-10-09 with dossiq/DqDashboard): he reviews, Claude facilitates and realigns board, spec, capability row and code; ledger ~/memcap-work/screen-review/STATE.md
- [[screens-board-look-round6]]: 9-11 Oct 2026 programme bringing dossiq, pipelinq, portaliq (and shillinq) screens to the drawn boards via nextcloud-vue; ledger and resume block in ~/memcap-work/screens/round6/STATE.md
- [[screens-on-identity-conduction-nl]]: Since 8 Oct 2026 every app screen design (Zuiddrecht canvases deel 1 and 2, the four school portals) lives in the design-system repo and is published at identity.conduction.nl/screens; new screens are designed there, not on claude.ai Design canvases
- [[seed-data-roadmap]]: ADR-016 mandates seed data in all apps; setup wizards are a future roadmap item; OpenRegister change seed-related-items extends ImportHandler for files/notes/tasks/contacts
- [[shillinq-backlog-closeout-2026-07-22]]: shillinq had 18 open OpenSpec changes; cleared 16 to archived (2857b34b), 2 left legitimately open. Most "0/x" and "done" changes were already built in prior sessions but never archived — verify-before-archive. Verify-loop recipe + key defects found.
- [[shillinq-compliance-programme]]: Shillinq audit results (2026-08-19) + programme plan — nav 29/6 over budget, payroll duplicates hrmq, begroting feature gaps, ADR scorecard
- [[shillinq-ia-refactor-2026-06-14]]: shillinq IA/architecture review → 9 OpenSpec changes (4 apps) — ALL implemented, merged to development + archived (full lifecycle DONE 2026-06-15)
- [[shillinq-nav-dashboard-fix-2026-06-12]]: shillinq nav dedupe + 11-cluster layout + financial dashboard — MERGED to development (PR
- [[shillinq-rule-engine-compliance]]: shillinq machine-checkable bookkeeping rule corpus + enforcement engine + lifecycle guards + audit; coverage trajectory
- [[shillinq-ui-test-and-invoice-fixes-2026-07-10]]: Shillinq (business-admin app) UI test pass — fixed the whole invoice-creation onboarding journey + AR list; wrote the missing academy tutorial
- [[sig-programme-parked-2026-11-04]]: SIG 4-star programme wound down and parked 4 Nov 2026; resume file, overview page still to publish, docs deploy fails because deploy-docs.yml does not pass the CF secrets
- [[site-parity-programme]]: portaliq React portal (/portal) ported to the Vue site renderer (/site) and retired; thematiq (EXAMPLE) school themes; learniq parent portal on /site. Ledger and live scripts under ~/memcap-work/site-parity/.
- [[spec-pipeline-performance]]: Performance times and lessons for the Specter → OpenSpec → Hydra spec pipeline
- [[specter-pipeline-v2]]: Full Specter→Hydra pipeline flow, per-app spec building phases, credential setup, containerization
- [[spectr-data-ingestion-and-cron-gap]]: Spectr NC app (:8080 register 2444) data-parity state, ETL portability bug, and the OpenBuild virtual-app cron/scheduling gap
- [[spectr-improvement-wave-2026-07-27]]: 2026-07-27 Spectr improvement wave executed: dual-register decision, hermiq-not-Ollama, consolidated scorecard live, self-refreshing decision layer in CI, 3 new decision pages e2e'd
- [[spectr-law-article-requirement-model-and-competitor-scope]]: Ruben's April 2026 Specter design decisions: laws and standards are read article by article from official sources (not stored as text), each article yields requirement koppelobjects that carry the AI rationale and point to canonical features tied to application types, and competitor scope includes allies and La Suite
- [[spectr-nextcloud-replatform]]: Plan to rebuild Specter (concurrentie-analyse) as configured NC app `spectr` — OpenBuild UI, OR data, flows, Hermiq skills; incl. OR→Hermiq agent-core move
- [[speech-services-voice-composer]]: Speech in the AI composer: browser engine = vendor cloud, hermiq's local whisper, per-agent voice* policy — shipped in nc-vue 2.9.0 (2026-08-20)
- [[store-over-federated-config]]: OpenRegister had two stores; the one users can see exchanges rows, the one that exchanges schemas and flows had no UI.
- [[summer-breeze-theme-2026-06-14]]: Summer Breeze airy theme built into nldesign app; env state change (nldesign enabled + token_set switched)
- [[tables-issue-prototypes-in-the-pool]]: 17 Dec 2026: every nextcloud/tables project issue #3420-#3481 is being prototyped in cloud pool lanes tables-proto-base + tables-proto-w1..w11 as DRAFT PRs on ConductionNL/tables (base proto/base), each with an insight note in tables-proto/insights/<n>.md on sig-pipeline/state
- [[tables-mcp-support-in-scope-via-context-agent]]: MCP support is in the Tables 3.0 App builder scope since 18 Dec 2026 (Frank wants it); it is built as api/2 tools in nextcloud/context_agent, not as an MCP endpoint in Tables
- [[tables-virtual-register-2026-07-09]]: Nextcloud Tables as read-only virtual registers in OpenRegister — MERGED (PR
- [[testing-architecture]]: Playwright + LLM test flows, CI integration, coverage metrics, and seed data for all Conduction apps
- [[thematiq-issue-programme]]: 2 Oct 2026 programme to solve every open ConductionNL/thematiq issue with 8 parallel lanes; coordinator merges
- [[ui-design-coverage-round-nov-2026]]: Ruben's 3-5 Nov 2026 round to draw every visible requirement of dossiq, learniq, portaliq and pipelinq on a /screens board, validate specs and then build (build round 2); decisions 277-349 and where the ledgers live
- [[universal-in-app-editing-adr041-2026-06-18]]: Phase-2 universal in-app editing — orange OpenBuild edit button on every manifest page; persistence = per-app manifest delta. nc-vue edit-shell+widget-library+openbuild backend ALL built; full edit→save→reload PERSISTENCE PROVEN LIVE on pipelinq 2026-06-18. Uncommitted.
- [[velocity-diagnosis-2026-09-12]]: Why development slowed in Sept 2026 (the verification treadmill), the numbers, the 8-point first-time-right plan, and where the miner scripts live
- [[walkthrough-close-button]]: CnWalkthrough got a ✕ close button (merged to nc-vue beta); pipelinq delivery gated on nc-vue beta publish
- [[wave3-multi-wave-closeout]]: Wave-3 exhaustive deep-review (2026-05-28) — 1,924 findings, 99 verified criticals, 81 fixed across 19 repos. Process lessons for future waves.
- [[web-push-notifications-2026-06-15]]: Rich browser Web Push (VAPID) notification tier shipped to development across hydra/openregister/pipelinq — action buttons, originApp hex icons, Open-client exemplar
- [[website-forms-to-pipelinq-leads-2026-07-11]]: conduction-website support/partner forms now create pipelinq leads via public OpenRegister create; ticket-supertype merge parked pending approval
- [[widget-library-to-ncvue-2026-06-21]]: launchpad→nc-vue widget library port + catalog deprecation + dead-code cleanup — COMPLETE (beta.121 published, both branches on development, CI green)
- [[wip-branch-consolidation-2026-07-11]]: 2026-07-11 fleet wip/* branch merge into development/beta — what merged, what was superseded, what remains parked (decidesk unify-decision-supertype INCOMPLETE)
- [[woo-journey-programme]]: Woo citizen journey J1-J6 across opencatalogi/portaliq/pipelinq/dossiq: built, e2e green, 21 PRs merged, films in a review artifact (2026-10-02)
- [[woo-tutorial-redo-2026-06-16]]: WOO academy tutorial UI-only redo + reshoot — foundation fixes, blockers, playwright-direct harness
- [[zuiddrecht-demo-environment]]: Programme from 13 Oct 2026 to put the Zuiddrecht demo municipality live on zuiddrecht.nl, cloud.zuiddrecht.nl and mijn.zuiddrecht.nl as a tenant on the Argo platform; decisions, platform repos and ledger
- [[zuiddrecht-demo-repo]]: ConductionNL/zuiddrecht (27 Nov 2026) is the self-serve Zuiddrecht demo: one docker compose up pulls a pre-built ghcr image with thematiq + launchpad baked in, themed and seeded on first boot
- [[zuiddrecht-pixel-programme]]: Zuiddrecht demo municipality, pixel-perfect match of Nextcloud apps + portaliq to the design boards; resume point and open drafts
- [[adding-a-board-to-a-specs-screens-md]]: A board counts for a spec once the spec's screens.md (or an open change's screens.md) names it as `- Board https://identity.conduction.nl/screens/board?id=<app>/<Board> (note)` on development, and the capability row's screen.board lists it; the design-system PR alone does not close the gap.
- [[forms-are-process-steps-programme]]: hrmq forms/process redesign programme 2026-08-21 — auto-forms render the data model not the process step; approvals wrote no provenance; gates learned pageTemplates; transition-inputs contract landed in OR+nc-vue
- [[nextcloud-tables-maintainer-preferences]]: What nextcloud/tables maintainers (blizzz, enjeck, jancborchardt) want in issues and PRs, learned from #3092-#3100, #3128, #3229, #3135 (Oct-Nov 2026): ids not uuids in daily routes, immutable slug, one behaviour per PR, JSON as text, permission on route AND service, questions with options.
- [[pipelinq-commercial-dashboard]]: Pipelinq commercial dashboard (PR
- [[pipelinq-or-abstraction-audit-roadmap]]: Full audit of pipelinq backend code that can move to OpenRegister abstractions — the 4 seams, candidate list, and what to keep
- [[spectr-automation-loop-capability-assessment]]: 2026-07-25 assessment — does Spectr have the data/pages/actions/automation to spot+assess+spec+build apps autonomously (hermiq/hydra off-load)? Verdict per goal.
- [[tables-project-management-lives-in-conduction-nextcloud]]: Since 30 Nov 2026 the buildiq parity / Tables App Builder project plan and draft issues live in Conduction's Nextcloud (cloud.conduction.nl, Talk/Nextcloud Tables), read and written through the Windows sync folder; GitHub docs/project is frozen.

<!-- MEMBERS:END -->
