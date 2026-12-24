---
name: active-archive
description: "Active-work log from before 2026-07-12, frozen"
metadata:
  type: reference
  node_type: hub
  hub: hub_history
  visibility: public
---
# Active-work archive (pre-2026-07-12)

**Belongs here:** old dated work notes that predate the hubs.
**Not here:** current work → [[hub_programmes]]

Older project entries, moved out of MEMORY.md to keep the index lean. Still live — just not the current focus.

## 2026-08-02 verification traps (moved out of the index 08-03 — all SHIPPED)

Six ways a suite went green while the thing under test did nothing. Kept together because the shared lesson is one sentence: **a passing assertion is evidence about the assertion, not about the system, until you have shown it can fail.**

- ⚠️🔥🔥🔥 [spreed bot lifecycle — 4 silent traps, all green under mocks](reference_spreed-bot-lifecycle-four-silent-traps.md) — swapped `BotUninstallEvent` args → uninstall removed NOTHING, returned success. ⚠️ `getSchema()`=NUMERIC id; 2 schemas share slug `agent` → `getSlugToIdMap()` picks WRONG. ✅ hq#121.
- ⚠️🔥🔥🔥 [openbuild ROLLBACK RESTORED NOTHING — wrote `manifest`+`version`, fields the schema does not declare](reference_or-application-schema-drops-unknown-write-fields.md) — OR **silently drops** unknown props. ✅ ob#94. 🔑🔥 a positive control MUST change a KNOWN prop to a NEW value.
- ⚠️🔥🔥🔥 ["the sidebar is broken" was a MODAL on top of it](reference_setup-wizard-modal-blocks-every-e2e-test.md) — wizard auto-opens on any UNMET OPTIONAL step; fresh Playwright contexts never carry the dismissal. 🔑🔥 **`elementsFromPoint()` names the blocker in ONE probe** (2 FALSE claims first).
- ⚠️🔥🔥🔥 [my "two emitters agree" matrix compared ONE implementation WITH ITSELF](reference_parity-test-compared-one-implementation-with-itself.md) — 🔑🔥 **prove the second path RAN**; positive control PER PATH. ⚠️ baseline-compare by FAILING TEST NAME not count.
- ⚠️🔥🔥🔥 [a field STRIPPED for security was also in the write-column map → strip = explicit NULL write, DESTROYING per-object RBAC](reference_strip-a-field-then-write-null-over-it.md) — 🔑🔥 **"strip from payload" ≠ "don't write it"**; caught only by asserting the CONSEQUENCE.
- ⚠️🔥🔥🔥 [a fixture written in the shape the CODE assumes cannot catch shape drift](reference_fixture-shaped-like-the-code-cannot-catch-shape-drift.md) — 🔑🔥 **drive the REAL producer in ≥1 test.** ✅ ob#85/hq#109. ⚠️ hermiq skill install NOT idempotent. ⚠️ INVERSE case 08-03: a fixture mirroring a CROSS-APP boundary key-for-key was RIGHT and the code was wrong ([[mcp-bridge-drops-undeclared-descriptor-keys]]).

## 2026-07-30 (moved out of the index 07-30 — SHIPPED)
- ✅🔥🔥 [3 nc-vue manifest keys that parse and DO NOTHING (PR #564)](reference_ncvue-manifest-keys-that-parse-and-do-nothing.md) — index `config.rowRoute` inert → rows dead on click; "no header ⇒ no card" is **the origin of the well-in-a-well**; KPI value ellipsised instead of its caption. ⚠️ fleet consumes npm `vue3` tag from `origin/feat/vue-3`, NOT the beta submodule.
- ✅🔥🔥 [new tenant filter cost 48,048 rows/request; a status nothing read hid 68 stuck rows (or#2204/#2205)](reference_new-tenant-filter-needs-an-index-and-a-reaper.md) — 🔑🔥 `ORDER BY pk DESC LIMIT n` hides a missing index from EXPLAIN's *cost* — read **Rows Removed by Filter**. 294ms→1.15ms. 🔑 ask what clears a status before shipping a read of it.
- ⚠️🔥 [concurrent session `git stash`ed my work; shared trees mix two sessions per FILE](feedback_concurrent-sessions-stash-and-mixed-trees.md) — 🔑 check `git stash list` before redoing; stage explicit paths; PR branch via `worktree add … origin/development` + cherry-pick, never `checkout -b` in the shared checkout.
- ⚠️🔥 [a killed `occ upgrade` strands the instance in maintenance mode](reference_occ-upgrade-killed-leaves-maintenance-mode-on.md) — version bump ⇒ whole instance "requires upgrade" and occ goes read-only. 🔑 background it, poll status.php; `maintenance:mode --off` explicitly. ⚠️ saturation, not the specs, caused 90s e2e goto timeouts.
- ✅🔥🔥 [openconnector event delivery 100% DEAD — UUID into INTEGER subscriptionId (PR #1102)](reference_event-message-subscription-uuid-into-integer-100pct-dead.md) — 🔑🔥 **0 rows on a should-accumulate feature = writes FAILING, not "no traffic"**; a 2-line API probe beats reasoning from schema. 🔑 fix BOTH sides of a field rename.
- ✅🔥🔥 [OR UPDATE is 15x a create, DELETE 6x, SEARCH is FREE (or#2201)](reference_or-crud-update-is-15x-a-create.md) — all repeated register/schema resolution, not the write. 🔑🔥 **I measured only creates and deferred the fix update/delete most needed** — budget per operation.
- ✅🔥🔥 [ADR-076: setup work in boot() runs on EVERY request](reference_setup-work-in-boot-runs-every-request.md) — 🔑🔥 **a version gate whose key is never WRITTEN is not a gate** (~28% of every request). 🔑 `register()` is FREE — "big Application.php = slow boot" is WRONG.

## 2026-07-29 (moved out of the index 07-30)
- 🔥🔥 [hermiq Talk approval reactions 100% INERT — green suite (PR #75)](reference_talk-reaction-payload-hybrid-shape-never-worked.md) — 🔑🔥 payload read from TWO shapes at once, matching NEITHER; **the fixture encoded the same hybrid so the bugs cancelled out**. 🔑 a negative test that passes because NOTHING RAN is worthless.
- 🔥🔥 [TWO bugs on EVERY OR object write, fleet-wide](reference_failsoft-catch-hid-100pct-failure-and-unmerged-fix.md) — 🔑🔥 **a fail-soft catch hid a 100% failure rate**. ⚠️ the fix existed on a branch 233 behind, NEVER MERGED — `git show origin/development:<path>` before believing a fix shipped.
- ✅🔥🔥 [OR object create 13.7s → p95 469ms (or#2186/7/8)](reference_or-object-create-schema-fanout-and-union-planning.md) — 🔑🔥 cost was the object-created dispatch, not storage: 96% of schema reads came from ONE listener answering a boolean. 🔑🔥 **deferring side effects without the acting user DELETES them** — silently.
- 🔥🔥🔥 [I blamed a "structural" 950ms floor that was MY BENCHMARK'S bcrypt](reference_nc-basic-auth-password-costs-600ms-bcrypt-per-request.md) — 🔑 **a floor you assume is structural needs the same attribution discipline as the code under test** — check how the harness AUTHENTICATES.
- ✅🔥🔥 [hermiq chat 91.4s→~10s; 3 bugs](reference_hermiq-chat-latency-is-84pct-pre-llm-overhead.md) — 🔑🔥 orphaned TODO: viewFilters computed but never passed → search hit ALL 2,728 tables (71s). 🔑🔥 MCP catalogue EMPTY: `extends` a removed class fails at AUTOLOAD not compile.
- 🔥 [hermiq blank page = STALE BUNDLE + un-reinstalled dep bump, 0 console errors](reference_stale-bundle-plus-uninstalled-dep-bump-silent-empty-render.md) — `<CnAppRoot>`→`<!---->` SILENTLY. 🔑 diagnose by **mtime** (src vs js) + installed-vs-declared version BEFORE component internals.

## 2026-07-27/28 (moved out of the index 07-30 — all SHIPPED)
- ✅🔥🔥 [fleet drift sweep — 7 PRs to development](project_fleet-drift-sweep-2026-07-26.md) — 🔑🔥 [openconnector CloudEvent guard compared IDs to SLUGS → 45,398/45,715 rows self-generated](reference_openconnector-cloudevent-guard-compared-ids-to-slugs.md) · 🔑🔥 [OR creates 13-99s: 5,135 schema seq scans/write, untyped ref = 2,728-branch UNION](reference_or-object-create-schema-fanout-and-union-planning.md).
- ✅🔥🔥 [hermiq Talk bridge SHIPPED (PR #62)](reference_talk-bot-bridge-gotchas.md) — `nextcloudapp://` bot = IN-PROCESS dispatch. 🔑🔥 `object.content` is a JSON ENVELOPE not text · 🔑🔥 bg job has NO session → every OR write is `Anonymous` (impersonate the speaker) · 🔑 [nested dot-path filters return total:0 SILENTLY](reference_or-nested-dotpath-filters-return-zero.md).
- ✅🔥🔥 [FIRST full hydra chain run — builder→reviewer→security→applier green; chain found 3 bugs in ITSELF](reference_hydra-full-chain-first-run-findings.md) — 🔑🔥 gates passed having inspected NOTHING (unresolvable base → empty scope → "0 failing"); applier `--read-only` fatal on `/home/claude/.config`; 🔑 `dev-run.sh` has NO applier stage = why it was never tested. Fixed `d44b5950`; merged `550c32f`.
- ✅🔥 [hydra reviewer verified live](reference_hydra-forge-config-never-crossed-container-boundary.md) — 🔑🔥 [egress pinned at t=0 SILENTLY DROPS rotated IPs; ~134s = OUR firewall](reference_iptables-allowlist-dns-rotation-silent-drop.md) · 🔑 `.env` validated-never-sourced → PAT sent to codeberg → `diff=0L`.
- ✅🔥 [hermiq skill wave LANDED (#54/#55, docs LIVE)](project_hermiq-skill-maturity-self-learning.md) — L1–L7 + paired evals + gated self-improvement; nc-vue sideEffects=beta.226 (🔑 BOTH wrapper glob + barrel entry) → 🔑🔥 [tree-shake = SILENT empty render](reference_ncvue-dist-sideeffects-treeshake-empty-render.md); 🔑🔥 www.conduction.nl = CF Pages FAILOVER (gh-pages DOESN'T reach prod; manual `wrangler pages deploy`).
- 🔥🔥 [openbuild #41 CLOSED = EIGHT defects](reference_openbuild-schema-designer-41-fixes.md) — 🔑🔥 **OR schema API = read-by-slug, WRITE-BY-NUMERIC-ID** (PUT/DELETE on slug/uuid → 404; every designer save silently no-op'd) · CnDetailPage create-form overlaid designer (`hasDefaultSlotContent` missed Vue-2.6 scoped slots → EVERY registry-backed page).
- 🔥🔥 [Spectr classifier keyword over-match](reference_spectr-classifier-erp-inkoop-overmatch-phantom-tam.md) — bare `erp` matched *ontwerp/onderwerp* → ~7,600 mis-files. 🔑 demand ALSO needs category-gating.
- 🔥🔥 [OR's vendored sabre/xml 4.1.0 breaks ALL DAV](reference_or-sabre-xml-shadows-core-breaks-all-dav.md) — shadows core→`remote.php/dav` 500→**Contacts blank ZERO console errors**. 🔑 fix=pin `^2.2`+composer update (`mv` NOT enough) · [CI-red hid ~17 bugs](reference_or-dead-ci-gates-hid-17-real-bugs-2026-07-26.md).

## 2026-07-11
- ✅ [OpenBuild gap analysis + feature wave](project_openbuild-gap-analysis-and-feature-wave-2026-07-11.md) — 8 merged. E2E fails = STALE SPECS (nav now Dashboard/Apps/Store) + copilot needs an AI provider.
- ✅ [nc-vue Related + geo + title](project_ncvue-related-geo-title-2026-07-11.md) — ncvue#155, openbuild#143, or#343. [[ncvue-vue-demi-defineComponent-crash]]
- ✅ [Website forms → pipelinq leads](project_website-forms-to-pipelinq-leads-2026-07-11.md) — live; ticket-supertype PARKED. LOCAL.
- ✅ [WIP-branch consolidation](project_wip-branch-consolidation-2026-07-11.md) — 10 merged; decidesk PARKED; ⚠️ wip snapshots can carry 45k junk files.
- ⚠️ [OpenBuild publish/nav + editor reactivity](project_openbuild-publish-nav-and-editor-reactivity-2026-07-11.md) — UNCOMMITTED.

## Standing gotchas that aged out of the index
- [OR public object create + anon rate limit + CORS](reference_or-public-object-create-and-anon-ratelimit.md) — enumerate ALL verbs in `authorization` or fail-closed breaks CRUD.
- [CnDashboardPage empty-state vs bodyWidgets](reference_ncvue-dashboard-empty-state-vs-bodywidgets.md) — fix `!hasWidgets && !hasBodyWidgets`.
- [npm --legacy-peer-deps prunes lockfile peers](reference_npm-legacy-peer-deps-prunes-lockfile-peers.md) — pruned 444 pkgs from doriath's lock (local build passed; `npm ci` in CI dies). `npm --save` rewrites openregister's `vue` pin → EOVERRIDE blocks ALL installs. Diff lock keys vs HEAD after a fleet bump.
- [procest cases nav + fleet dialogs-v6](reference_procest-local-lib-build-break-dialogs.md) — dialogs v6 bump ALONE breaks builds; also needs `resolve.fallback={path:false}`. CI is STRUCTURALLY BLIND (only a LOCAL build catches it). Don't re-enable useLocalLib in opencatalogi/pipelinq/shillinq (STALE sibling).

## 2026-07-10
- ✅ [ncvue dep-install](project_ncvue-dependency-install-actions-2026-07-10.md)
- ✅ [OR federation OCM](project_openregister-federation-2026-07-10.md) — or#337
- ✅ [Procest DE demo](project_procest-german-federal-demo-2026-07-10.md) — [[ncvue-cnmapwidget-barrel-and-lazy-chunk]]
- ✅ [LaunchPad audit](project_launchpad-feature-audit-2026-07-10.md)
- ✅ [Shillinq UI test + invoice fixes](project_shillinq-ui-test-and-invoice-fixes-2026-07-10.md) — [[browser-pool-shares-one-chrome]]
- ⚠️ [Fleet branch consolidation](project_fleet-branch-consolidation-2026-07-10.md) — ROTATE GH OAuth token in push logs.

## 2026-07-09
- [OB icon-picker](project_openbuild-wizard-icon-picker-2026-07-09.md) — [[openbuild-app-icon-serving-dark-route-shadow]]
- ✅ [Tables virtual register](project_tables-virtual-register-2026-07-09.md) + [dbal](project_dbal-virtual-registers-2026-07-09.md)
- [OB GitHub shop](project_openbuild-github-shop-and-sync.md); [Spectr cron gap](project_spectr-data-ingestion-and-cron-gap.md)
- [LaunchPad=mydash half-rename](reference_launchpad-mydash-halfrename.md); [NC DEBUG→165GB](reference_nc-debug-loglevel-disk-blowout.md)

## 2026-07-08 (nc-vue)
- ✅ [list view + folder sidebar](project_ncvue-list-view-and-folder-sidebar.md) — [[nc-immutable-cache-bust]]
- [icon-picker + md-WYSIWYG](project_ncvue-icon-picker-markdown-wysiwyg-2026-07-08.md) — not applied

## 2026-07-07 fleet (LOCAL / authored)
- [detail-page redesign](project_detail-page-fleet-redesign-2026-07-07.md); [apply+beta align](project_apply-and-beta-alignment-2026-07-07.md); [App Store audit](project_appstore-audit-2026-07-07.md)
- Reviews: [audit](project_fleet-audit-2026-07-07.md) / [4-dim](project_fleet-sweep-4dim-2026-07-07.md) / [code+ADR](project_fleet-review-2026-07-07.md)
- [OR review](project_openregister-review-2026-07-07.md) — HIGH: audit-hash, RBAC, JWT

## Longer-running threads
- [Doriath = OR credential leaf](project_doriath-credential-leaf.md); [OR credential-broker](project_credential-broker.md)
- [Scholiq IA](project_scholiq-ia-restructure.md); [Spectr re-platform](project_spectr-nextcloud-replatform.md); [Hermiq](project_hermiq-nextcloud-hermes-port.md); [layered-deltas](project_layered-versioned-app-deltas-2026-06-21.md)
- Portaliq: [external portal](project_portaliq-external-portal.md) + [dynamic-UI](project_portaliq-dynamic-ui-engine.md) MERGED, BLOCKED on eHerkenning/DigiD (openconnector#99)
- [Pet Store](project_petstore-demo-and-openbuild-tutorial.md) ([editors](reference_openbuild-onboarding-editors.md), [ADR-049](project_adr049-widgets-as-config.md))
- [ADR-047 DSAR→OR](project_adr047-avg-dsar-to-openregister.md) — not started
- pipelinq→OR: [abstraction roadmap](reference_pipelinq-or-abstraction-audit-roadmap.md) / [i18n](reference_pipelinq-translatable-render-and-chart-reference-labels.md)

## Moved from MEMORY.md 2026-07-12 (shipped; kept for reference)
- [nc-vue icon sweep: 6 surfaces → CnIconBrowser](reference_ncvue-icon-browser-url-icon-injection.md) — ✅ 07-12 (#162/#172/#176/#180 → beta.193); url-icons had NO inject → NL Design sets unreachable in widget config forms.
- [nc-vue validator ajv-formats crash](reference_ncvue-standalone-validator-ajv-formats-crash.md) — 🔥 ✅ 07-12: runtime `require('ajv-formats')` tree-shook to `{}` → white-screened EVERY consumer SPA (jest green, browser dead). ncvue#157+#159 → beta.178.
- [Pages-editor dataSources refresh](project_pages-editor-datasources-refresh-2026-07-12.md) — ✅ beta.187. `CnAppRoot.provide()` runs ONCE → stale schema dropdowns; fix = `dataSourcesLoader` prop + refresh-on-open. ⚠️ PUBLISH RACE: cut the beta from merged HEAD, **grep the tarball**, then pin.
- 🎫 pipelinq ticket-supertype (#373) + nav/IA cleanup (#374) — shipped 07-12. Parked branch was NOT green: `ticket.title` accidentally `translatable:true` → all 79 titles became `{"nl":…}` maps → every migrated ticket UN-EDITABLE (masked: OR resolved the map on read). ⚠️ Merging a parked branch: dev had moved 53 commits.

## Moved from MEMORY.md 2026-07-12 (compaction)
- ✅ [OR date-time drift → objects un-editable](reference_or-magicsearchhandler-datetime-drift.md) — or#345; findAll() hydrator never normalised `format:date-time` → every UI edit 400'd, EVERY app.
- ✅ [Related widget: note-add + lone-tab title](project_ncvue-related-widget-note-and-tab-title-2026-07-12.md) — ncvue#163 merged + beta.190 + openbuild#153; NcActionInput has NO input `name` → `FormData.get('text')`=null → note silently never POSTed.
- ✅ 07-12 nc-vue branch consolidation — beta⇄development in sync (#174/#177/#179/#181/#183); all editor modals → NcDialog, `src/modals/`→`src/dialogs/` per ADR-004 (export names keep `…Modal`, NOT breaking).
- ✅ [NC ?v= cache buster fixed fleet-wide](reference_nc-immutable-cache-bust.md) — `?v=` STRIPPED when debug=true while .htaccess caches 6mo; fixed in dev-up.sh (.github#67); dev-up health check counted empty mounts as healthy.

## Moved from MEMORY.md 2026-07-14 (hooks compacted; detail lives in each linked file)
- ⚡ [tableExists rescans info_schema + bare-UUID scans all tables](reference_or-tableexists-and-bare-uuid-n1.md) — registers+stats **76s→~4s** (or#381/#382/#383); icon 2s→0.87s (openbuild#168). 🔥 or#382: `getTableName('')`=`*PREFIX*` literal (unresolved in raw SQL) → per-schema counts silently 0; anchor on `openregister_table_` marker. ⚡ or#383: endpoint counted twice; derive by summing per-schema. Isolate cost: short-circuit a deployed call + time it. ⚠️ mount-desync again; `docker restart nextcloud`, NEVER `app:disable`.
- 🔥 [Batching an N+1 blew NC's 1000-expr IN() cap](reference_nc-in-list-1000-and-uncovered-find.md) — or#384/#388. **The fix for an N+1 became the next bug**: 1,233 schema ids in one `IN()` → Oracle ERROR every request. Chunk ANY unbounded `PARAM_*_ARRAY`. `find()`'s `uuid OR slug OR id` is **index-uncovered**; `findMultipleOptimized` is **id-only, no RBAC/org filter** → keep a `find()` fallback. ⚠️ `docker logs postgres` query counts are CONTAMINATED by parallel sessions — use NC's own `executed N queries` line.
- ✅ [ADR-063 MCP-platform + VNG wave](project_mcp-platform-and-vng-wave-2026-07-12.md) — DONE (19 changes). ⚠️ descriptor key-whitelisting dropped hint fields at 3 sites — grep every rebuild hop. Audit logs session user NOT agent principal.
- ⚠️ [Specter global linkers OOM Docker](reference_specter-global-linkers-oom-docker.md) — unscoped linker downed Docker; `validate <c> --type change --strict`. · ✅ [Schema-delete cascade](reference_verify-executing-code-not-the-deployed-bundle.md) beta.198: NC l10n has NO `%s`; prove executing code via `.toString()`. [check:strict CAN'T FAIL](project_schema-delete-cascade-2026-07-12.md).
- [KCC schema.org consolidation](project_kcc-schemaorg-consolidation-2026-07-12.md) — procest dup's pipelinq KCC; `task` slug collided across 3 apps. 
- ✅ [Relations didn't work in FORMS](reference_ncvue-object-reference-form-fields.md) — beta.203+openbuild#162. `fieldsFromSchema` DROPPED `type:object` $ref props; `normalizeRef` passed JSON-Pointer as schema id. Assert `field.widget` NOT `field.type`. Magic tables LAZY.
- 🔥 [Widget defaults CANNOT heal placed widgets](reference_widget-defaults-cannot-heal-placed-widgets.md) — beta.208/209/210 (ncvue#212/#213/#214, openbuild#166). Map grey box (`basemaps:[]`); table em-dashes (`title` vs schema `name`). Fix at RENDER. beta.210: marker tooltip + table fallback use `@self.name`, NOT field-sniffing.

## Archived from index 07-15 (completed waves; lessons preserved here)
- ✅ [Procest wave-2: ALL 14/14 MERGED](project_procest-wave2-feature-build-2026-07-13.md) — workup doc procest#199 = **108 features mapped to their abstraction layer** (35 already in procest, ~30 by abstraction, 14 W2, ~15 deferred) — READ IT before speccing procest features. 🔥 **Phantom-ticked tasks.md AGAIN** (all boxes checked, only the deletion implemented). 🔑 Stuck PR → PATCH its base (was `main`) then merge; org=`Conduction` NOT ConductionNL.
- ✅ 07-12/13 market-gap waves (`project_*-2026-07-12.md`; [ADR-063 MCP+VNG](project_mcp-platform-and-vng-wave-2026-07-12.md)). ⚠️ builders die at session/spend limit → RESUME from worktree. 🔒 hermiq#57: returning `false` for "unrecognised" IS fail-open. [[scholiq-market-gap-wave-mechanics]]
- ✅ [OR CRUD-perf + HPB wave 07-14](project_or-crud-perf-and-hpb-wave-2026-07-14.md) — ALL 8 PRs MERGED (or#399-405 + integration-fix or#415, ncvue#217). Final gate: full-suite name-diff vs base = ZERO new failures, 16 fixed; bootstrap stub-order fix cleared ~900 env errors (1261→70). Issues or#406-410, ncvue#218 for follow-ups. ncvue beta publish + consumer bumps = next step (ncvue#218).

## 2026-07-16 — completed programmes moved out of the index
(Full hooks, verbatim. Terse pointers remain in MEMORY.md.)
- ✅ [scholiq market-gap: 621 features classified, 3 waves (15+21+2) MERGED+ARCHIVED 07-12/16](project_scholiq-market-gap-wave-2026-07-12.md) — 🔥 wave-3 WHITESPACE (competitor pass returns ZERO): sovereign-ai-guarantee #105 (locality DERIVED from broker host-locking, **unverified never green**) + portable-learning-record #106 (learner HOLDS record, can't delete school's BRON — import service has NO ObjectService dep). 🔥 MODIFIED delta naming a canonical-absent requirement passes `--strict` but breaks `openspec archive` → reframe MODIFIED→ADDED. 🔥 Codeberg HTTPS push 504s under volume → SSH push (`land-change-ssh.sh`).
- ✅ hrmq ~40 PRs MERGED — first OSS Dutch payroll ENGINE (`lib/Payroll/`, integer cents). **Anchor €3.800→netto €3.081,17 = regression contract; new tax year = table+fixtures+VERSION only.** 🔥 engine-touchers build SEQUENTIALLY. · [AI-companion flip OR→hermiq](reference_or-hermiq-proxy-loopback-dev-fix.md) — ncvue#219 default=hermiq; 🔥 dev-proxy `allow_local_remote_servers=true`+`Listen 8080`.
- ✅ **Procest programme DONE ~52 PRs — waves [2-3](project_procest-wave3-2026-07-14.md)·[4](project_procest-wave4-deferred-tracks-2026-07-14.md)·[5](project_procest-wave5-final-gaps-2026-07-16.md)**. 🔥 **Prove "pre-existing": diff test NAMES vs a pristine baseline, not exit codes.** 🔥 "IRootFolder regression" = dangling `vendor/nextcloud/ocp/OCP` symlink. 🔒 hermiq empty tool-list = FAIL-OPEN → `tools:['__none__']`.
- ✅ [OpenConnector market-gap: **26 MERGED** 07-14/16](project_openconnector-market-gap-wave-2026-07-14.md) — 1407→1669 tests. 🔑 "unbuilt" backlog mostly already-implemented-but-never-archived → docs-only closes. 🔴 `processSyncRule()` swallowed → **every endpoint `synchronization` rule was DEAD**. 🔥 N agents adding ctor params to one hot service = ArgumentCountError only at merge.

## 2026-07-17 — completed programmes
(Moved out of the index verbatim; their detail lives in the linked project files.)
- ✅ [scholiq market-gap — 3 waves MERGED+ARCHIVED](project_scholiq-market-gap-wave-2026-07-12.md) — 🔥 wave-3 whitespace #105/#106 still unverified. 🔥 MODIFIED delta naming a canonical-absent req breaks `openspec archive` → reframe to ADDED.
- ✅ hrmq ~40 PRs MERGED — first OSS Dutch payroll ENGINE. **Anchor €3.800→netto €3.081,17 = regression contract.** 🔥 engine-touchers build SEQUENTIALLY. · [AI-companion flip OR→hermiq](reference_or-hermiq-proxy-loopback-dev-fix.md).
- ✅ [OR perf + live-updates programme 07-14/16](project_or-crud-perf-and-hpb-wave-2026-07-14.md) — or#406-410/#430 (**actor-forwarded listener jobs**, kill switch `listenerDeferral=inline`) + beta.212-214; 21 apps bumped. 🔥 ncvue#221/#227: manifest pages + v2 grids inherit live updates ZERO-wiring (shared `conduction-objects` store was plugin-less; v2 holder was a stale snapshot → read-through accessors).
- ✅ **Procest programme DONE ~52 PRs** — [w2-3](project_procest-wave3-2026-07-14.md)·[w4](project_procest-wave4-deferred-tracks-2026-07-14.md)·[w5](project_procest-wave5-final-gaps-2026-07-16.md). 🔥 **Prove "pre-existing": diff test NAMES vs a pristine baseline, not exit codes.** 🔒 hermiq empty tool-list = FAIL-OPEN → `tools:['__none__']`.
- ✅ [OpenConnector market-gap — 26 MERGED](project_openconnector-market-gap-wave-2026-07-14.md) — 🔴 `processSyncRule()` swallowed ⇒ every endpoint `synchronization` rule was DEAD. 🔥 N agents adding ctor params to one hot service = ArgumentCountError only at merge.

### OR annotation traps (full hooks, moved from the index 2026-07-17)
- ⚠️ [OR annotations: TWO placement mechanisms](reference_or-annotation-placement-two-mechanisms.md) — `hydrate()` FOLDS top-level `x-openregister-*` by prefix (Schema.php:1356); `ANNOTATION_VOCABULARY` gates elsewhere. **Top-level placement is NOT presumptively a phantom** — I briefed agents with that wrong premise; one correctly refused. Verify folded? / in-vocabulary? / read-by-a-real-engine? — only the last absent = true phantom.
- 🔥 [lifecycle dialect drift → annotation SILENTLY IGNORED](reference_or-lifecycle-dialect-drift-silently-ignored.md) — `initialState`/`states`/`default` instead of canonical `initial` ⇒ "no status workflow applied" across shillinq/docudesk/scholiq/procest/decidesk. Same family: fragment w/o `slug` skipped (hrmq#84), union `type:[...]` aborts schema (hermiq#104). ⚠️ **NEVER sweep local checkouts — 40-80 commits stale ⇒ 275 false hits vs 2 real.**

### writeOnly boundary + fleet MCP (full hooks, moved from the index 2026-07-17)
- 🔒 [Fleet MCP adoption — 13 apps](reference_fleet-mcp-adoption-lessons.md) — provider often the ONLY authz rule. ✅ or#419/#420/#426 (per-key import isolation; writeOnly `@self.relations` leak or#429; content-aware import gate). 🔑 MCP JSON-RPC needs `OCS-APIRequest: true`; derived `{schema}_{verb}`.
- 🔥🔥 [OR writeOnly render boundary — TWO strip paths](reference_or-writeonly-render-boundary.md) — **only `_render:false` preserves a writeOnly secret, NOT `_rbac:false`** (3 dead fixes on that confusion). `renderEntity` AND `redactWriteOnlyFromRows` (**admins leaked every secret until or#460/#462**). ⚠️ spec said "every render" but the cheap path isn't one → the leak was spec-conformant. Test through the CONTROLLER; a scripted mutation that no-ops = fake green.

### env-bricking traps (full hook, moved 2026-07-17)
- 🔥 [OCP dev-stubs autoloaded → instance dead](reference_ocp-stubs-autoloaded-brick-the-instance.md) — stubs in `tests/bootstrap.php`, NEVER composer autoload. · 🔥 [vendor sabre/xml shadows core → CalDAV 500](reference_or-vendor-sabre-shadows-core-caldav.md). · 🔑 [Share the CONTRACT, not just the component](reference_share-the-contract-not-just-the-component.md).
- 🔥 [entities lacked hydrate()→audit 0 rows](reference_or-entity-missing-hydrate-silent-dataloss.md) — swallowed catch = broken feature, healthy app. · [SystemOperationContext](reference_or-system-operation-context.md). · ⚠️ [Stale local checkouts = FAKE wip](reference_stale-local-checkouts-fake-wip.md) — diff vs origin/development FIRST.
- ✅ [Credential injection + **ADR-064 custody**](reference_credential-appside-injection.md) — 🔥 never store secrets in a schema; store credentialRef. or#404+ocon#168, ADR-064 hydra#107 + `mint()` or#440. 🔑 master-data *authority*=OR, secret *custody*=Doriath; mint() sessionless, infra creds=org scope. ⚠️ real leaks = `consumer.authorizationConfiguration` + `event_subscription.protocolSettings`.

### completed programmes moved from index (2026-07-17)
- ✅ [OpenBuild FULL UI build test 07-17](reference_openbuild-ui-build-test-2026-07-17.md) — AI resolves "THIS app" from `cnAiContext` ⇒ ob#172 retracted. 🔥 fixed ob#173 (hrmq import overwrote OpenBuild's `application` schema — slugs differ only by CASE), ob#175, ncvue#233. 📋 ob#176/#177/#178.
- 🔒 [Claude Max CLI + governed MCP/egress — LIVE E2E](reference_hermiq-llm-runner-exapp-deploy.md) — hermiq#120. 🔥 `--tools ""` EXCLUDES MCP tools; never deny `ToolSearch`. 🔥 Task 8 = PDP-per-CONNECT proxy; title-gen `agentId:null` ⇒ tolerant egress mint. ⏳ or#465, hermiq#124.
- 🔥 [Tool grants: TWO id spaces + escalation + dead editor](reference_or-toolwhitelist-function-vs-tool-id.md) — `listTools()` per TOOL, `invokeTool()` per FUNCTION ⇒ `list_schemas` grants ZERO **and** `openregister.schema` over-grants `delete_schema` (or#464). 🔥🔥 empty resolvedIds → `listTools([])` = **ALL TOOLS**. 🔑 PUT key = `grants`.
- 🔥 [OR bulk saves wrote ZERO audits/events](reference_or-bulk-save-side-effects-were-dead.md) — classification gated on keys the mapper never returns; or#430; never mutate audit rows after hash seal.

## 2026-07-23 — shipped threads moved out of MEMORY.md
- ✅ [OpenBuild glyph cube→layers, BOTH nc-vue lines](reference_ncvue-openbuild-glyph-two-lines-and-procest-build.md) — beta.218 + 2.0.3. 🔑 beta PRs from `hotfix/*`/dev/main.
- ✅ [HERMIQ flow/graph builder — P1 MVP LIVE (PR#26/#28)](project_hermiq-flow-graph-builder-2026-07-23.md) — GraphExecutor + event listener + /api/graph/run. ⚠️ hermiq BIND-MOUNTED to 8080; opcache needs `apachectl -k restart`.
- ✅ [procest visual drag-drop flow builder LIVE](project_procest-visual-flow-builder-2026-07-23.md) — CnFlowCanvas in nc-vue; or#2042. 🟢 published-dist crash FIXED in 2.0.4.
- ✅ [Spectr AppDetail widgets + OR query-backed virtual schemas](reference_spectr-appdetail-competitive-widgets.md) — 🔥 `@object.slug` dead in OpenBuild → filter `@objectId`+`app_id`.
- 🔥 [fleet GitHub Actions was OFF → rulesets blocked ALL beta/main PRs](reference_github-actions-disabled-blocked-rulesets.md) — 43 repos re-enabled. ⚠️ existing PRs need close+reopen.
- ✅ [apps-extra flipped GitHub-primary](reference_github-primary-migration-2026-07-23.md) — 17 repos. 🔑 force-push guard also blocks `reset --hard origin/<shared>`.
- ✅ [overnight fleet consolidation](reference_concurrent-goal-sessions-share-one-instance.md) — 19 repos. 🔑 dual occ upgrade HUNG shared instance.

## 2026-07-24 — completed 07-23/24 market deep-dives (moved out of MEMORY.md)

- ✅ 07-23/24 softwarecatalog market deep-dive → 8 ff specs MERGED + LIVE-TESTED on 8080 — sc#377 rbac (closed a LIVE cross-org leak)/#381 org-merge/#382 facets/#383 eol-feed/#384 TIME/#385 sbom/#389 bio + ocon#1054 leaf. 🔥🔥 **Live test found 4 defects that 396 green tests missed** (facets 500 = ObjectEntity-vs-array return-shape drift [[or-objectservice-findall-signature-and-fake-drift]]; org picker dead; sbom 500≠404; **app root 404 for EVERY user** [[nc-duplicate-route-name-collision-needs-postfix]]) → all fixed sc#392. 🔥🔥 [[swc-register-changes-need-forced-import]] — `occ upgrade` ships schema changes DEAD. Roadmap sc#394; ⚠️ **#379 live-exploitable**. Market: GEMMA = read-only registry → sync UP not replace; ArchiMate+federation+open-data = unclaimed bundle.
- ✅ [07-23/24 App Versions deep-dive → 10 ff specs BUILT+MERGED](project_app-versions-market-deepdive-2026-07-23.md) — NC core forward-only *by decision* = moat; PRs #85-#106. 🔥🔥 2 defects behind green tests, caught by live run: [downgrade guard crashed on every refusal](reference_nc-l10n-placeholder-params-and-fake-drift.md) #108 + `symfony/console` as PROD dep #107. 🔧 [throwaway-container live-verify](reference_isolated-nc-container-live-verify-recipe.md). 🔥 `competitor` needs `productLine`.
- ✅ [07-24 DocuDesk report pipeline for MANIFEST apps — E2E-verified](reference_docudesk-report-pipeline-for-manifest-apps.md) — dd PR#326/#328 + ncvue PR#524 + spectr PR#9. 🔥 searchObjectsBySlug SKIPS object-source (use setRegister/setSchema+searchObjectsPaginated) · 🔥 payload tokens=EXACT-string only · ⚠️ openbuild bundle deploy=runtime-only.


## 2026-07-28 — settled 07-25/26 threads moved out of MEMORY.md

- 🔥 07-26 Spectr weekly-sync cron was DEAD — 🔑 `lfs:true` missing→syncs EMPTY DB masked by `|| true` (fixed).
- 🔥 [07-26 La Suite local-run (NOT executed)](reference_lasuite-local-run-and-spectr-preservation.md) — Keycloak 8080 COLLIDES; 🔴 `spectr-spike_*` volumes ORPHANED→NEVER `volume prune`.
- 🔥🔥 [07-26 Federated config sharing — one OR standard](project_federated-config-sharing.md) — IShareableConfigType + org-allowlist; flows #2134 + schemas #2135 MERGED.
- 🔥🔥 [07-25 cross-app leaf RENDER is Vue-MAJOR-bound](reference_cross-app-leaf-render-vue-major-bound.md) — V3 leaf throws under OB host V2; fix=`mount(el,props)`.
- 🔥🔥 [07-25 softwarecatalog SBOM #385](reference_swc-sbom-stale-config-and-magic-drop-and-e2e-gotchas.md) — 🔑 `voorzieningen_config` STALE after schema joins→404; wrong-entity props→OR magic mapper SILENTLY drops keys.
- ✅ [07-25/26 La Suite colour parity (nldesign)](reference_lasuite-parity-and-govt-theming.md) — 🔑🔥 token match ≠ visual parity (diff caught VIOLET vs blue 539/593). `brand-override.css` GENERATED. shell→#182.
- ✅ [07-25 FLEET schema-title i18n — 7 apps + cnTranslate](project_fleet-schema-title-i18n-2026-07-25.md) — 🔑 NAMES English, TITLES translated at DISPLAY via `cnTranslate`, NOT OR metadata-i18n.


## 07-30 (moved out of the index 07-31, full entries)

- 🔥🔥 [07-30 OR async listener deferral is BUILT (17/17) but has ZERO fleet adoption](reference_or-event-deferral-built-but-zero-fleet-adoption.md) — 🔑🔥 `lib/Service/Deferral/` exists and solves the no-session trap; **3 users, all in openregister; 0 of 63 cross-app**. Don't redesign — adopt. 🔑 84 listeners wake on EVERY object write and self-filter (async moves them, doesn't remove them). 🔑 `*ing`=PRE must stay sync (15), `*ed`=POST async candidates (134). ⚠️ dev NC is **mod_php not fpm** → no `fastcgi_finish_request`. ⚠️ named-arg `registerEventListener` breaks naive greps (69 vs 156 vs true 149).
- ✅🔥🔥 [07-30 OR update resolved the SAME UUID 4× across every magic table before doing any work (85a30ae2)](reference_or-update-delete-unscoped-uuid-lookups.md) — 🔑🔥 every site had register+schema **in hand** and passed `null`; `setRegister()` does NOT scope a call that decides scoping from its own ARGS (`$hasScope`). 🔑🔥 biggest win was a **no-op**: post-save `unlockObject()` = 780ms scanning to find nothing locked. ⚠️ unscoped delete = URL scope never enforced (security). ⚠️ probe log root-owned → `@file_put_contents` silently dead, read as "stale opcache". 🔑 read/search were NEVER slow — that was host load.
- ✅🔥🔥 [07-30 an overlay that doesn't HIDE content breaks only CLICKS (hermiq #79)](reference_overlay-breaks-only-clicks-not-visibility.md) — 🔑🔥 nc-vue AI-companion FAB sat on the chat Send button; every visibility assertion passed, only the click was intercepted. 🔑 `CnAiCompanion` gates on injected `cnAiContext.pageKind==='chat'` but nc-vue only WRITES it from CnIndexPage → hand-written views never opt out. ⚠️ `cn-wizard-dialog` ignores Escape.
- ✅🔥 [07-30 openspec --strict reads only the FIRST LINE for SHALL/MUST](reference_openspec-first-line-must-carry-shall-must.md) — a line-wrap or an `@e2e exclude` on line 1 fails an already-normative requirement; hermiq 92/5 → **97/0**. ⚠️ `--strict` alone = "Nothing to validate"; needs `--all`.
- ✅🔥🔥 [07-30 portaliq portal content CLIPPED by NC guest #content — below-fold UNREACHABLE (d235e4d)](reference_portal-content-clipped-by-nc-guest-content-no-scroll.md) — 🔑🔥 NC guest `#content`=`position:fixed;overflow:clip`; a public SPA must own its OWN scroll or content taller than the viewport is clipped. Masqueraded as a Playwright "outside viewport" flake — backend+JS correct all along. Fix=`#portaliq-portal{height:100%;overflow-y:auto}`.
- ✅🔥 [07-30 OR FileService needs an ObjectEntity, not a bare UUID string (bac6606)](reference_or-fileservice-needs-objectentity-not-string-id.md) — 🔑 `addFile/getFiles/getFile` given a string id → 502 upload / empty listing / dead download; resolve via `ObjectService::find()` first. ⚠️ `ObjectEntityMapper` GONE (→MagicMapper).
- ✅🔥🔥 [07-30 e2e unrunnable fleet-wide, TWO unrelated reasons (or#2209, oc#1111)](reference_e2e-blocked-by-globalsetup-race-and-zombie-workflow.md) — 🔑🔥 global-setup timed out on a header it reported VISIBLE = navigation race (`waitForSelector` retries a STALE handle). 🔑🔥 oc `Tests` startup_failed forever — disabled in Feb, silently re-enabled; can't-START = 0 coverage + every PR red. 🔑 **did a failing workflow EVER succeed before bisecting?**
- ✅🔥🔥 [07-30 ADR-077 icon vocabulary — 51 menu entries rendered NO icon fleet-wide](reference_cnappnav-mdi-name-renders-nothing.md) — 🔑🔥 **an unregistered MDI name in CnAppNav renders NOTHING, not a fallback**; legacy `icon-*` masked it (11 apps `registerIcons()` NO ARGS looked fine). 🔑 57 invented names; shillinq ALIASED them locally so they broke only when copied. Merged 18 repos + gate 60.
- ✅🔥🔥 [07-30 "Widget not available" on EVERY nc-vue registry widget = app never called `registerBuiltinDashboardWidgets()`](reference_registerbuiltindashboardwidgets-tree-shake-widget-not-available.md) — webpack tree-shakes the bare side-effect import. 🔑🔥 **ZERO console errors, custom widgets still render** → looks half-built. e2e: assert `.cn-dashboard-page__unknown` count 0.

## Moved from index 2026-08-02

- ✅🔥🔥 [v2 channels were parsed then DISCARDED — now applied](reference_openbuild-v2-channels-parsed-then-discarded.md) — 🔑🔥 **4th half-extended round trip in one workstream**; publish is the half that kept getting extended. Checklist: serialize→bind→push→fetch→parse→**APPLY**. ⚠️ openbuild has NO `vendor/` → the 40-gate suite **silently skips phpstan**.
- 🔥 [App Versions forge → 4 bugs](reference_app-versions-fixture-forge-and-3-install-bugs.md) · [e2e→3](reference_appstore-catalog-30mb-and-appconfig-blob-trap.md) · [glyph](reference_ncvue-openbuild-glyph-two-lines-and-procest-build.md) · Portaliq · 🔑 path-form goto on hash routers=dead.
- 🔥🔥 [/woo green-but-dead + ADR-037 monolith trap](reference_woo-orphaned-capability-and-resolve-sentinel-drift.md) — 🔑 NEVER add schemas to the register MONOLITH · 🔥🔥 [OpenSpec: ONLY `### Requirement:` parses; `archive` SILENTLY DELETES legacy `### REQ-NNN:`](reference_openspec-requirement-header-form.md).
- ✅🔥🔥 [RESOLVED: "broker denies inside a FlowRunService run" = an UNRENDERED PLACEHOLDER](reference_broker-verdict-differs-inside-a-flow-run.md) — 🔑🔥 **THREE layers blurred it** (swallowed catch → `credential not found`; opaque `Request not permitted`; caller fallback) → symptom looked like `spawn ENOENT`. Fixing the swallow (or#2245) exposed it in minutes.
- ⚠️🔥🔥 [08-01 a param existed on BOTH sides of an HTTP boundary and not IN it](reference_field-dropped-at-http-boundary-both-sides-tested.md) — both suites green, feature dead. 🔑 `spawn ENOENT` looks like a bad CLONE. Fix: ROUTE test + STRUCTURAL check.
- ⚠️🔥🔥🔥 [08-01 the hermiq egress jail could NEVER start, and is the WRONG control](reference_hermiq-sidecar-egress-jail-optional-and-inactive.md) — 🔑 **NET_ADMIN does NOT help — a cap is not in an unprivileged user's permitted set**. 🔑🔥 **every assertion was a `grep` over its source** → green said nothing.


## Condensed from MEMORY.md index 08-02 (full text preserved)
- ⚠️🔥🔥🔥 [08-02 my "two emitters agree" matrix compared ONE implementation WITH ITSELF](reference_parity-test-compared-one-implementation-with-itself.md) — `searchAcrossMultipleTables()` only takes the UNION path with **>1 pair**; one pair falls back to the QueryBuilder emitter. 🔑🔥 **prove the second path RAN** — the small-input branch is the one a minimal test hits and the one that delegates. 🔑 run the positive control **PER PATH** (4 paths → 4 controls); one control can't tell "both wired" from "both the same code". ⚠️ baseline-compare by FAILING TEST NAME not count (964≡964, but 8→11).
- ⚠️🔥🔥🔥 [08-02 a field STRIPPED for security was also in the write-column map → strip became an explicit NULL write, DESTROYING per-object RBAC on every save](reference_strip-a-field-then-write-null-over-it.md) — 🔑🔥 **"strip from the payload" ≠ "don't write it"**; to leave a column alone keep it OUT OF THE COLUMN LIST. Sharing an object was enough to un-private it. 🔑🔥 caught by tests asserting the **CONSEQUENCE** ("stays hidden"), while every mechanism-assertion passed. ⚠️ I blamed 2 wrong layers first; discriminator = re-probe with a **freshly-read** entity.
- ⚠️🔥🔥 [08-02 OR per-object `_authorization` action override: DENIED on find, RETURNED by both list emitters](reference_or-per-object-authorization-leaks-on-list.md) — live leak since Wave-12 Fix 5; `resolveSchemaAuthorization()` passes NO object. ✅ `private` scope SHIPPED on all 4 paths (`ObjectScopeResolver`, one SQL predicate) — groups 2+3 of or#2241. 🔑 non-admins still can't set `scope` (`stripSelfInjectionFields` strips `authorization`) → task 4.0.
- ⚠️🔥🔥🔥 [08-01 a perf cache SILENTLY DELETED RESTRICT-protected data — token keyed on `MAX(updated)`, a column NOTHING WRITES](reference_cache-token-on-a-column-nobody-writes.md) — 🔑🔥 caught only because the USER asked "do we still have integrity onDelete?"; the docblock claimed *"a stale index is impossible"*. 🔑🔥 **REPRODUCE THE BUG FIRST** — 3-way on a DISPOSABLE instance (dev 409 / PR-head 204 **data loss** / fixed 409); without the middle row "blocked" only proves the cache never engaged. 🔑 the dead column was ALREADY breaking JSON-LD ETags → **grep a dead column's READERS, they're all wrong**. ⚠️ earlier run was a FALSE POSITIVE — schema PUT rejected `409 acknowledgeBreaking`, relation never existed.
- ⚠️🔥🔥 [08-01 `composer check:strict` is GREEN-BUT-DEAD in 20 of 26 repos](reference_cache-token-on-a-column-nobody-writes.md) — `psalm`/`phpstan`/`phpmd` (and openregister's **`test:all`**) all end `|| echo '…skipping'` → **always exit 0**; only `lint`+`phpcs` can fail it. A PR showed ✅ while breaking **191 tests**. 🔑 shillinq already ships the correct `if [ -f … ]` pattern. ⚠️ 891 of 1935 OR schema slugs contain UPPERCASE — "slugs are lower-kebab" is FALSE (I briefed it wrong; kebab-casing would have broken shillinq).
- ⚠️🔥🔥🔥 [08-02 a fixture written in the shape the CODE assumes cannot catch shape drift](reference_fixture-shaped-like-the-code-cannot-catch-shape-drift.md) — 8 tests green while the applier read channels from the wrong level and would have done NOTHING. 🔑🔥 **drive the REAL producer in ≥1 test.** ✅ apply-v2-channels SHIPPED (ob#85, hq#109); live: spectr declared 42/42, hydra 94 skills, DB byte-identical. ⚠️ hermiq skill install is NOT idempotent (no uuid, no existence check) → re-install duplicates.
- ✅🔥 [07-31 spectr PR#91 — TED carries the WINNER, spectr never asked](reference_ted-carries-winner-names-spectr-never-syncs-them.md) — winners 2.9%→**41.0%**. ⚠️ `docker exec` without `-i` eats a heredoc.

## Moved from MEMORY.md 2026-08-03 (still valid, just older)
- ⚠️🔥🔥 [08-02 OR per-object `_authorization` override: DENIED on find, RETURNED by both list emitters](reference_or-per-object-authorization-leaks-on-list.md) — ✅ `private` scope shipped on all 4 paths (or#2241). 🔑 non-admins still can't set `scope` → task 4.0.
- ⚠️🔥🔥🔥 [08-01 a perf cache SILENTLY DELETED RESTRICT-protected data — token keyed on a column NOTHING WRITES](reference_cache-token-on-a-column-nobody-writes.md) — 🔑🔥 **REPRODUCE THE BUG FIRST**, 3-way on a DISPOSABLE instance. 🔑 grep a dead column's READERS, they're all wrong.
- ⚠️🔥🔥 [08-01 `composer check:strict` GREEN-BUT-DEAD in 20 of 26 repos](reference_cache-token-on-a-column-nobody-writes.md) — gates end `|| echo …skipping` → always exit 0; a PR showed ✅ while breaking **191 tests**. ⚠️ OR slugs are NOT lower-kebab (891/1935 uppercase).
- ✅🔥 [07-31 spectr PR#91 — TED carries the WINNER, spectr never asked](reference_ted-carries-winner-names-spectr-never-syncs-them.md) — winners 2.9%→**41.0%**. ⚠️ `docker exec` without `-i` eats a heredoc.


## Moved from the index 2026-08-06
- ⚠️🔥🔥🔥 [OR's `McpProviderBridge` REBUILDS descriptors — keys outside `PASSTHROUGH_KEYS` are DROPPED cross-app](reference_mcp-bridge-drops-undeclared-descriptor-keys.md) — fail-closed consumer ⇒ OUTAGE.
- ⚠️🔥🔥🔥 [`method_exists()` is FALSE for NC Entity magic setters](reference_method-exists-is-false-for-nc-entity-magic-setters.md) — launchpad restore never restored anything. 🔑 assert values reaching the MAPPER, with fixtures DIFFERING from every default.
- ⚠️🔥🔥 [links + email invites were WRITE-ONLY in OR sharing](reference_write-only-capability-listed-by-a-narrower-set.md) — 🔑🔥 a capability you cannot SEE you cannot REVOKE. Only a UI e2e found it.
- ⚠️🔥🔥🔥 [a seeded row with NO organisation is an ORPHAN — write SUCCEEDS, org-scoped read shows nobody](reference_seeded-row-invisible-org-scoped-read.md) — 2 investigations read "store empty" as "write failed", the OPPOSITE. 🔑🔥 assert BOTH what the writer BELIEVED and what the store CONTAINS.
- ⚠️🔥🔥 [the ADR-037 `+frag.<md5>` version gate is a COIN FLIP](reference_frag-hash-version-gate-is-a-coin-flip.md) (`version_compare` reads build metadata LEXICALLY) · ⚠️🔥🔥🔥 [a config import SEEDS objects, so EVERY app's listeners fire](reference_config-import-fans-out-to-every-app-listener.md) — 12+ min at 100% CPU; `SystemOperationContext::isActive()` exists and NO listener checks it.
- ⚠️🔥🔥 [a bind-mounted app's `info.xml` bump 503s the WHOLE instance](reference_bindmount-app-version-bump-503s-whole-instance.md) — 🔑🔥 discriminator = are NEXTCLOUD CORE endpoints also 503? Fix = `occ upgrade`.
- ⚠️🔥🔥🔥 [`roave/security-advisories` PINNED 3-5 MONTHS STALE fleet-wide](reference_roave-security-advisories-pinned-stale.md) — 🔑🔥 `dev-latest` is only the CONSTRAINT; the LOCKFILE pins a commit. ⚠️ `php -S` 404s any path resolving to an EXISTING DIRECTORY.

- ⚠️🔥🔥🔥 [an OR schema with NO `authorization` block is DEFAULT-OPEN for update](reference_or-empty-authorization-block-is-open-omission-closes.md) — 🔑🔥 the guarded controller was NOT the path the UI used; UI text is not enforcement. hq#127.
- ⚠️🔥🔥🔥 [OR flow `retry()` was an OPEN IDOR](reference_rbac-false-resolver-inherited-by-controllers.md) — `_rbac: false` correct for the ENGINE, inherited by its controllers. **Grep it; ask per call site if a REQUEST reaches it.** · ✅ [OR object-level SHARING shipped](reference_or-per-object-authorization-leaks-on-list.md).
- ⚠️🔥🔥 [4 ways a branch LOOKS like unmerged orphan WIP and isn't — 198 of 252 were false](reference_judging-whether-a-branch-is-really-unmerged.md) — 🔑🔥 a SQUASH-merged tip is never an ancestor; match merged-PR `headRefName`.
- ⚠️🔥🔥🔥 [`vue3-apexcharts` PROPRIETARY since 1.9.0 — in our EUPL-1.2 apps](reference_vue3-apexcharts-proprietary-since-1-9.md) — 🔑🔥 a caret does NOT move an already-resolved prerelease → verify from the LOCKFILE. · [exports-map pkgs break DIRECTORY aliases; wrong `publicPath` returns 200 text/html](reference_vue3-webpack-exports-map-alias-and-publicpath.md).

## Moved out of the index 2026-08-07 (all shipped; still live)

- ⚠️🔥🔥 **the flow canvas read the PRE-inversion model after the documents migrated** — it looked for `type` on each EDGE, found none (exactly what a migrated flow looks like), and printed "No step type" on all 16 lines while the ENGINE ran fine. 🔑 every layer below the DOM was green. ✅ hermiq#159 + or#2354. 🔑 the registered router type is `openregister.route`, NOT `...router` — guessing an id from the class name (RouterNode) draws no branch ports and looks correct.
- ⚠️🔥🔥🔥 [`[ -d $repo/.git ]` is FALSE in a WORKTREE (.git is a FILE)](reference_dot-git-is-a-file-in-worktrees-so-d-test-skips-fetch.md) — 5 of 8 repos never fetched, so I analysed STALE refs. 🔑🔥 the tell came from ANOTHER command: `remote ref does not exist` = my refs are stale. Work-list fell **65 → 4** after a real prune; re-derive after fixing the instrument. 🔑 delete only if PR `MERGED` **and** tip ≤ `mergedAt`.
- ⚠️🔥🔥🔥 [a VERIFICATION step that MUTATES what it verifies](reference_npm-legacy-peer-deps-prunes-lockfile-peers.md) §3 — local **npm 11** prunes OPTIONAL entries CI's **npm 10.8.2** demands; my build loop's `npm install` re-pruned all 8 lockfiles I'd just fixed. 🔑 `npm ci` locally does NOT reproduce → `npx npm@10.8.2 ci --dry-run`.
- ⚠️🔥🔥🔥 [the fleet pinned an UNPUBLISHED npm version and every job stayed GREEN — from the Actions CACHE](reference_unpublished-npm-pin-green-from-cache.md) — 🔑🔥 `time` KEEPS an unpublished version, `versions` DROPS it. npm never reuses a number ⇒ repoint, never republish.
- ⚠️🔥🔥🔥 [`playwright-test-path` is INERT without a config AT that path](reference_playwright-test-path-inert-without-its-own-config.md) — TWO bases: `testDir`←config dir, `storageState`/`globalSetup`←**CWD**. ⚠️ an OCS 200 is not success (`ocs.meta.statuscode`).
- ⚠️🔥🔥🔥 [I DESTROYED a PR: a rejected `gh pr merge --delete-branch` still deletes it](reference_gh-pr-merge-delete-branch-closes-on-rejection.md) — UNMERGED + unreopenable. **Confirm `--json state,mergedAt`.**
- ⚠️🔥🔥🔥 **SIX green-but-dead suites in one day** → [active-archive.md](active-archive.md). 🔑🔥 a passing assertion is evidence about the ASSERTION until you have shown it can fail.
- ⚠️🔥🔥 [an EMPTY `credential.helper` in a LOCAL config wipes the GLOBAL one — my push SILENTLY didn't happen](reference_empty-credential-helper-silent-push-failure.md) — 🔑🔥 `git merge-tree --write-tree` doesn't exist in git 2.25.1 ⇒ it reported CONFLICT UNIFORMLY. 🔑 **uniformity across independent inputs ⇒ suspect the INSTRUMENT.**
- ✅⚠️🔥🔥 [08-04 **Codeberg is RETIRED — GitHub is the only forge**](reference_second-live-ci-on-codeberg-invisible-to-github.md) — 🔑🔥 I read recency as authority; the discriminator is a retirement commit dated AFTER the last activity. ⚠️ ~81 `.forgejo` residue workflows remain.
- ⚠️🔥🔥🔥 [TWO MDX constructs SILENTLY break hydration on a GREEN build](reference_mdx-block-jsx-and-autolink-break-hydration.md) — a block-level JSX tag whose children span LINES (`<p>` in `<p>` → parser splits → authored tag renders EMPTY), and a bare email inside an `<a>` (auto-linked → `<a>` in `<a>`). Hit **7×**. 🔑🔥 INVISIBLE: build green, page renders, screenshots perfect — **only the console says so**, so assert 0 console errors on EVERY route. Found 5 broken pages on first run. Locate by diffing SSR HTML vs hydrated DOM, not by reading MDX.
- ⚠️🔥🔥🔥 [a STALE Docusaurus cache ships the OLD code on a GREEN build and manufactures a PHANTOM bug](reference_docusaurus-stale-cache-manufactures-a-phantom-bug.md) — `rm -rf .docusaurus` is NOT enough, **`node_modules/.cache` too**. 🔑🔥 typing `ls` "closed the banner and saved consent" = a perfect fake keybinding bug; the old component was still bundled. **Grep the artifact for a new-code-only string (or a changed CSS hash) before believing the browser.**
- ⚠️🔥🔥 [`@conduction/docusaurus-preset` has NO working release path](reference_preset-publish-died-with-codeberg.md) — semantic-release lived on RETIRED Codeberg, and manual `npm publish` fails **EOTP** (needs the human's 2FA). 🔑🔥 the tell was `package.json 0.1.1` vs npm `3.28.0` — **a version wildly behind the registry means automation computes it; check that automation still runs.** ⚠️ `prepack` REWRITES `src/css/tokens.css` in the tree.

## Moved from MEMORY.md index 2026-08-10 (full text preserved)

- 🏁🔥🔥🔥 **08-09 ALL 64 GATES PROVEN by planted true positives** (.github#277+#278) → [dead-gates.md](dead-gates.md). **Only the planted-TP method ever exposed a blind gate.** Worst: **gate-20 had NEVER fired in any repo in its entire existence** (pattern began with `->` ⇒ grep parsed it as OPTIONS, exit 2; `2>/dev/null || true` ate message AND status). Six gates (56–61) printed `PASS` over **unopened scopes**; **gate-59 was wrong in BOTH directions at once**; **56/57 passed over a CRASHED INTERPRETER** (57 had reported 20 real findings on the same tree one run earlier). 🔑 **a suite can fail because the WORLD changed** — `test_gate_45_to_55_acceptance.sh` fails identically on pristine main, expecting blocking where #250/#260/#280 made pre-existing orphans **ADVISORY**; separate *absent-finding* from *advisory-finding* before filing. ⚠️ **`test_gate_route_registration.sh` hardcoded its runner = a mutation check that COULD NOT FAIL.**
- ⚠️🔥🔥🔥 [**08-09 FOUR of my OWN findings were mis-measured in one session**](reference_my-own-measurements-outran-their-evidence.md) — "174 unconditional skips" (**114 of 118 GUARDED**) · "35 inert `@var`" (**0 exist**) · a gate-19 fix **already landed on main** · a schema_cache migration that was **1 table of 2** and left an UNPREFIXED raw-SQL path dead. 🔑🔥 **the disease that makes a check pass without measuring also makes a FINDING without measuring** — before fixing shared tooling check whether it moved (`git rev-list --left-right --count`), and search for a duplicate branch BEFORE writing code. 🔑 correct the claim **where it was read** (issue/PR body), not only to the user.
- 🔴🔥🔥🔥 **08-06 HALTED on the Anthropic MONTHLY SPEND LIMIT — agents cannot start.** Full measured handover → [project_fleet-cicd-truthfulness-programme.md](project_fleet-cicd-truthfulness-programme.md). **3 of 16 fully green** (openregister, opencatalogi, procest); rest 2–4 fails. ⚠️🔥 **a gates green on a MAINLINE PUSH scopes ~1 FILE** — the honest measure is the `development → beta` sync PR, and that says **~3,900 findings** (gate-19 alone ≈ 700 Playwright tests). ⚠️ `Quality Report` is a PURE AGGREGATOR in all 16 — never count it as debt.
- 🔴🔥🔥🔥 **08-09 handover** → [project_2026-08-09-handover.md](project_2026-08-09-handover.md). 🔑🔥 **`main` has NEVER been measured anywhere in the fleet** — docudesk last green **2025-12-12**, opencatalogi `startup_failure`, and procest+openconnector had **ZERO runs** because their `main` carried a workflow with **no `push:` trigger** (the fix never rode the release train). ✅ procest#773 + openconnector#1199 → both 0 runs → 1, failing honestly. .github#285. **4 decisions blocked on a human**: is `main` gated (3 floor PRs wait) · oc#1180 install-time behaviour · #1183 MariaDB dialect · #1190 sync succeeds while transferring nothing. **Playwright genuinely green 6 of 16.** ⚠️ do NOT redo: build-toolchain (zero measured benefit) · gate-19 guarded-skip (already on main).
- ✅🔥🔥 **08-07 handover — dependency + Playwright sweep** → [project_2026-08-07-dependency-and-playwright-handover.md](project_2026-08-07-dependency-and-playwright-handover.md). **Playwright now ON in 15 of 16 repos** (enabled ≠ green — 3 merged deliberately RED). 6 items BLOCKED: petstore#39→`beta` (human-gated, unpublished pin), shillinq#440 (peer session owns), Playwright-green (multi-session), openconnector#1174 (symfony/console major), build-toolchain (zero measured benefit), OR#2184. 🔑 **`git clone --branch X` = SINGLE-BRANCH refspec ⇒ `origin/<other>` never exists ⇒ 4 false "push DID NOT LAND"; verify with `git ls-remote`.** 🔑 piping into `tail` DISCARDS exit status.
- ⚠️🔥🔥🔥 [NC33 EXPANDED `OCP\DB\IResult` 6→13 methods — an incomplete test mock SILENTLY CAPS the suite at NC≤32](reference_nc33-expanded-iresult-mock-pins-suite.md) — valid on 32, **FATAL on 33**, and nothing reports it because the matrix never asks for 33. 🔑🔥 also: openconnector declared `min-version="28"` while its own `<app>openregister</app>` dependency declares **32** ⇒ the APP STORE advertised a range it cannot deliver. ⚠️ a missing HARD dep was only a `##[warning]`, so the run continued and failed 70s later on MISSING TABLES — reads like a migration fault. ✅ openconnector#1173. 🔑 check `min-version` ≥ max of every `<app>` dependency's floor.
- 🔴🔥🔥🔥 **08-08 "63 OF 63 APPLICABLE GATES RAN" IS OVERSTATED — 436 findings hid behind it.** Gates **19, 25, 63** are diff-scoped INSIDE their own helpers, below the runner's base resolution; on an empty diff they call **`_pass`, never `_skip`**, so `--require-full-coverage` CANNOT SEE THEM — gate-63 prints `PASS` while its log says `gate skipped`. Run direct at root: **gate-19 = 404 scenarios with no e2e; gate-25 = 32 endpoints with no contract test**. ✅ .github#242. 🔑🔥 **this invalidates the coverage line itself — the one artefact the programme leaned on to prove a run was honest**; a coverage assertion only sees the skips its subordinates choose to report. ⚠️ `gate19_exit=255` while stdout said 404 ⇒ the byte carries **neither count nor status**. **Read stdout, only stdout.** ⚠️ Also .github#243 (**gate-25 leaks `set -e` ⇒ run ABORTS, 38 gates never execute**) · #216 (gate-38 flags a MOUNT POINT, 8 templates/6 apps).
- ⚠️🔥🔥🔥 [**gate-19 RETURNED ITS FINDING COUNT AS AN EXIT STATUS — a byte**](reference_gate-19-count-returned-as-exit-status.md). 266 findings reported as **10**; **256 would have reported PASS**. openconnector's real gate-19 number was 266, not the 21 I acted on for a whole session. 🔑🔥 the helper's own stdout said 266 on the same run — **two numbers for one measurement means one came through a lossy channel.** ✅ .github#209.
- ⚠️🔥🔥🔥 **DEAD GATES — 13 causes, 3 shapes: falsely GREEN · falsely RED · permanently PENDING** → [dead-gates.md](dead-gates.md). Worst: a MISSING HELPER made gate-7 report PASS over 11 real IDOR endpoints. ⚠️ **CANCELLED = no verdict** — and cancelled jobs surface as "fail" in `gh pr checks`. ✅ .github#147.
- ⚠️🔥🔥🔥 **The floating-caller / pinned-callee contract has broken 4 ways** (#168 path-by-name · #173 default flip ⇒ exit 98 · v20 all-22-pinned ⇒ 16 dead · 08-06 swept 11 repos → v1.5.0) → [dead-gates.md](dead-gates.md). 🔑🔥 a pinned ref is a SILENT expiry date; pair a shared fix with a CONSUMER-REF SWEEP, and verify each path AT the tag. ⚠️ filed .github#178 (gate-28 fails every FRONTEND-ONLY PR) + #183 (mainline push: base==HEAD ⇒ exit 99, gates NOTHING).

## Moved from MEMORY.md 2026-08-11 (index size)
- ⚠️🔥🔥 **08-10 TEN openregister tests asserted against WHICHEVER APPS WERE INSTALLED** — `class_exists()` autoloads. Worst: a test that **could not pass however lazy the code was** — it measured the harness. Same family as [nc33-iresult](reference_nc33-expanded-iresult-mock-pins-suite.md).
- 🔴🔥🔥 **08-06 fleet CI/CD truthfulness** → [fleet-cicd](project_fleet-cicd-truthfulness-programme.md). ⚠️ gates green on a **mainline push scope ~1 FILE**; the honest measure is the `development → beta` PR: **~3,900 findings**.
- 🔴 **08-09 handover** → [handover](project_2026-08-09-handover.md). 🔑 **`main` has NEVER been measured anywhere in the fleet.**
- ✅ **08-07 dependency + Playwright sweep** → [dep-handover](project_2026-08-07-dependency-and-playwright-handover.md). 🔑 `git clone --branch X` = single-branch refspec ⇒ false "push DID NOT LAND".
- ⚠️🔥🔥 **08-11 the Newman cookie-jar finding DID NOT REPRODUCE** (NC34) → [newman-jar](reference_newman-cookie-jar-runs-as-whoever-authed-last.md). Jar without Basic → `997 not logged in`; those cookies authenticate nobody. **I had propagated it into prompts as fact.** 🔑 a memory is a claim with an expiry date.
- 🔥🔥🔥 **08-11 fleet gate sweep, 10 agents** → [dead-gates.md](dead-gates.md) · [exemption-reasons](reference_an-exemptions-reason-is-a-testable-claim.md). **gate-4 had NEVER audited anything** (`.gitignore` hid `composer.lock`). **A test asserted the INVERSE of its own name** — **2 correct fixes were reverted** because of it. 🔑 **full scope is NOT a superset** — gates 29/47/48/61 need a diff.
- ✅ **08-11 `mydash` RETIRED → `launchpad`** → [mydash-retired](project_mydash-retired-renamed-launchpad.md). Archived since 05-29; CLAUDE.md still listed it so I measured an archived repo. 🔑 a queued run there looks like a slow one (one sat **180 h**).
- 🏁🔥🔥 **08-09 ALL 64 GATES PROVEN by planted true positives** → [dead-gates.md](dead-gates.md). **Only the planted-TP method exposed a blind gate.** gate-20 had never fired in any repo; six printed `PASS` over unopened scopes; two passed over a **crashed interpreter**.


## Moved from MEMORY.md 2026-08-13

- 🔴🔥🔥🔥 **`git status` in an apps-extra submodule worktree reports EVERY file DELETED** → [submodule-core-worktree](reference_submodule-worktrees-inherit-core-worktree.md). Shared `core.worktree` points every worktree at the MAIN checkout; **`git -C <wt>` does NOT protect you**. Fix: `git config --worktree core.worktree <abs>`. ⚠️ **a verdict IDENTICAL for all N candidates is not a test** — 08-12 an `xmllint` xpath returned `ERR` for all 18 apps; xmllint was **not installed**.
- ✅🔥🔥 **Merging branches across the reformat** → [reformat-merge](reference_merging-branches-across-a-wholesale-reformat.md). Per conflicted file: did development touch it OUTSIDE the adoption commit? **0 ⇒ format-only** (`--ours` + the repo's OWN fixer); **>0 ⇒ real**. 🔴 **format-then-merge DOUBLES conflicts.** 🔑 a commit SUBJECT can say the opposite of its diff.

## Dutch→English vocabulary programme (08-14) — detail moved from MEMORY.md

- 🔴🔥🔥🔥 **A rename breaks every boundary where the name is a CONTRACT** →
  [[rename-crossing-boundaries]]. Six, **none caught by
  php -l / phpstan / psalm / phpcs / tests**: a VNG payload POSTed **verbatim** ·
  **one of six** `REQUIRED_FIELDS` translated ⇒ every DSO verzoek fails · a stored
  `oc_preferences` key orphans saved values · **`Db\Entity` property IS a COLUMN** ·
  `routes.php` `controller#method` resolves at REQUEST time ⇒ **dead route, static all
  green** · a hyphen is outside `[A-Za-z0-9_]` ⇒ **slugs renamed, files not**.
- 🔴🔥🔥 **`(?![A-Za-z0-9_])` excludes the `Test` suffix** — test FILES renamed,
  classes kept Dutch names, PHPUnit printed "Class X cannot be found" and carried on:
  **103 tests stopped running**. 🔑 **the COUNT is the tell — 2173 → 2276.**
- ⚠️🔥 A Vue **computed** renamed on the read side only ⇒ `.length` of `undefined`.

## Public surface / throttling (08-14) — detail moved from MEMORY.md

- 🔴🔥🔥🔥 **A GUARD NOBODY HAS WATCHED REFUSE IS A GUARD NOBODY HAS TESTED.** The
  coverage ratchet refused my CRM branch ("adds 211 statements, no tests") — those
  statements WERE the guards, and **not one test asserted they deny anybody**. The deny
  test failed instantly on `BrpController::lookup()`: **200, not 403 — the BSN lookup
  had NO guard**, while its cheaper sibling `validate()` did. 🔑 **gate-7 stayed
  SILENT**: the body had `resolveActorRole`/`doelbinding` checks it read as
  authorisation. "gate-7: 50→1" was measured right; it never meant what I took it to
  mean. Auditing found **4 more** (BookingAdmin::markNoShow, Contract::summary /
  renewalMetrics, Cti::clickToDial).
- ⚠️🔥🔥 **I then over-corrected**: a blanket guard on `Contract::transition`, and **10
  existing tests caught it** — it already had `isAuthorized(uid, contract)`, a
  PER-OBJECT check my name-scan missed. It would have locked owners out of their own
  contracts. 🔑 **grepping for the SHAPE of a guard finds the wrong set in BOTH
  directions.**
- 🔴🔥🔥🔥 **My verify harness silently mixes branches** →
  [[verify-harness-mixes-branches]] — invented a "semantic merge conflict"
  that did not exist; **copy `lib/.` and `tests/.` WHOLE**.
- 🔑 **"public means portaliq" is ~HALF right** (ADR-081; ~31 are inbound webhooks).
  ✅ **10 of 15 apps, ~126 public endpoints, NO brute-force machinery.**


## Public endpoints / throttling — full detail (moved from MEMORY.md) (08-14) — ✅ 358 public, 0 unthrottled, gate-82 live, ADR-081/082
- 📋 [two-forms-of-publicpage](reference_two-forms-of-publicpage.md) · [bruteforce-disable-flag](reference_bruteforce-disable-flag-is-not-a-kill-switch.md) · [throttle-wrong-layer](reference_throttle-measured-at-wrong-layer.md) · [harness-mixes-branches](reference_verify-harness-mixes-branches.md) · [active-archive.md](active-archive.md).
- 🔴🔥🔥🔥 **`#[PublicPage]` AND `@PublicPage` are BOTH honoured — a sweep counting one reports ZERO for the other.** "161/161 throttled" counted only the attribute; both forms = **200 unthrottled, 199 invisible**. 🔑 **proved by curl, not by reading.** ⚠️ excluding docblocks was right for prose *mentions*, wrong for the annotation. 🔑 **152 public, not 223** — line-anchor the pattern; a 30% overcount, all alarming.
- 🔴🔥🔥 **FOUR silent measurement failures in one sweep**: a checker that missed the endpoint already proven vulnerable · one that **crashed at import** and with `2>/dev/null` read as clean · **my grep was wrong, not the tool** · **I measured the WORKING TREE**, 1–9 commits behind, inflating by 49. 🔑 `git archive origin/development`. ⚠️ `$?` after a pipe is the LAST stage.
- 🔴🔥🔥🔥 **The brute-force DISABLE FLAG IS NOT A KILL SWITCH** — `sleepDelayOrThrowOnMax()` never reads it, so blocks stay live **up to 12h**, and `resetDelayForIP()` returns early when disabled: **the flag cannot clear its own leftovers.** 🔑 enable → `occ security:bruteforce:reset <ip>` → disable, then a POSITIVE restore check (`401`, not `429`).
- 🔴🔥🔥🔥 **A guard nobody has watched refuse is a guard nobody has tested** — the deny test returned **200, not 403**; the BSN lookup had no guard and **gate-7 stayed SILENT** (it read `doelbinding` checks as authorisation). ⚠️ I then over-corrected and 10 tests caught it: **grepping for the SHAPE of a guard finds the wrong set in BOTH directions.**
- 🔴🔥 **Both halves or neither** — `#[BruteForceProtection]` ENFORCES, `registerAttempt()` COUNTS; both ship DISABLED on the dev box, so the first 70-request run measured the INSTANCE. 🔑 **a 429 control needs TWO discriminators**: an unannotated endpoint at the same volume, and a different action from the same IP at the same moment. ⚠️ `oc_bruteforce_attempts` EMPTY ≠ nothing counted (Redis) · a shared `action:` is a shared bucket BY DESIGN.
- 🔑🔥 **Anonymous reachability ≠ exposure** — anon `totalCount` 0 vs admin 221; only the anon-vs-admin control separates "empty" from "filtered". ✅ **gate-82** counts both forms; an annotation on an unrouted class is `inert`. 🔑 **CI's package invariant caught what review didn't.**

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (0)


<!-- MEMBERS:END -->
