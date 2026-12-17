---
name: hub_platform
description: "Nextcloud, nc-vue, hydra and fleet-app platform behaviour that is not OpenRegister-specific"
metadata:
  node_type: hub
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-21T12:54:06.916Z
  visibility: public
---

# Platform gotchas & environment

**Belongs here:** server, app framework, nc-vue components and manifests, hydra pipeline, fleet app conventions.
**Not here:** OpenRegister → [[or-gotchas]]; pure UI/CSS/a11y → [[hub_ui-layer-traps]]

## From the MEMORY.md index (moved 2026-10-15)
- 🔴🔥**AN APP THAT LEADS openregister ON DEXIE GOES DARK** → [dexie-drift](reference_an-app-that-leads-openregister-on-dexie-goes-dark.md). 🔑nc-vue 2.57.1 loads Dexie lazily; the pin rule is RELAXED (Ruben 09-27); don't re-pin.

## Key technical references — [evergreen-refs](evergreen-refs.md)
- 🔴🔥**I NEARLY DELETED 5 GUARDS ON ANOTHER APP'S STUB** → [contract-tree](reference_verify-a-contract-against-the-tree-the-app-resolves.md). 🔑**grep `autoload_psr4.php`; main AND development.**
- 🔴🔥**A FLAG SET BUT NEVER READ IS A COMMENT** → [flag-never-read](reference_a-flag-set-but-never-read-is-a-comment-not-a-guard.md) · 🔴🔥**A PREFLIGHT REFUSAL CAN MEAN THE *BOX* IS BEHIND** → [box-behind](reference_the-box-serves-a-branch-that-predates-your-merge.md). 🔑**`docker exec grep` the CONTAINER's copy.**
- 🔴🔥**A GATE PACKAGE CAN SHADOW THE APP'S CONTRACT NAMESPACE** → [gates-contract](reference_hydra-gates-vendored-contract-shadows-the-real-one.md) · [stub-never-fires](reference_a-stub-never-fires-when-the-real-class-is-cloned.md) · [doubles-pinned](reference_test-doubles-pinned-to-a-signature-that-moved.md).
- 🔴**GATES COME FROM `.github@main`** · **HYDRA HAS NO DATABASE** · **`<install>` = the ONLY unconditional repair hook** → [or-gotchas](or-gotchas.md).
- 🔴🔥**A body `widgets[]` SHORT-CIRCUITS the typed page component** → [body-short-circuit](reference_a-body-widget-short-circuits-the-typed-page-component.md) · 🔴**widget resolution: the danger is the ORDER** → [two-registries](reference_two-widget-registries-with-disjoint-vocabularies.md).
- 🔴🔥**`readOnly:true` BREAKS CREATE on a `required` prop, NO BACKEND BYPASS** → [readonly-create](reference_readonly-drops-the-field-from-the-create-form.md) · [readonly-no-bypass](reference_readonly-has-no-backend-bypass.md).
- 🔴**FLEET PAGE TYPES: 319 of 1,427 pages aren't index/detail/dashboard** → [detail](evergreen-refs.md#fleet-page-types-2026-08-20).
- ✅**nc-vue dist-tags: `latest`=2.9.0, `vue3`=2.3.0.** 🔴🔥**NPM 10 CANNOT `npm ci` AN NPM-11 LOCK** → [npm10-lock](reference_npm10-cannot-ci-an-npm11-lock-and-setup-node-ships-npm10.md) · 🔴**`node_modules` drifted from LOCK = DEAD app** → [stale-node-modules](reference_stale-node-modules-green-build-broken-app.md).
- More: [evergreen-refs](evergreen-refs.md#moved-from-the-index)

## Silent feature loss / dead declarations — [detail](evergreen-refs.md#silent-feature-loss--dead-declarations-2026-08-21)
- 🔴🔥**A CONFIG KEY NO COMPONENT READS IS A COMMENT** → [dead-config-key](reference_a-config-key-no-component-reads-is-a-comment.md) · 🔴🔥**A GENERATED-YET-COMMITTED FILE ROTS INVISIBLY** → [generated-drift](reference_a-generated-file-that-is-committed-rots-invisibly.md).
- **A PROPERTY RENAME IS A *REFERENCE* MIGRATION TOO** · **A SKIP AND A PASS LOOK ALIKE** · **assert on manifest IDs / `data-testid`, not Dutch strings.**

## Dev environment — [dev-environment](dev-environment.md)
- 8080 admin:admin · `php` = NATIVE 8.3 · no xdebug/pcov · `gh` snap **can't read `/tmp`** · **`pkill -f` MATCHES YOUR SHELL** · ⚠️**cap agents at 4** · **`df -h /` first.**
- 🔴🔥**PHPUnit in a clone needs a COPIED `vendor/`, never SYMLINKED.** · **apps-extra are SUBMODULES: CLONE fresh for big merges.** · 🔴**never `rm -rf` the dir your shell is IN.**
- 🔴**ExApp wrappers REMOVED from env 2026-08-21** · **hermiq phpunit runs IN-CONTAINER** → [wrappers-removed](reference_exapp-wrappers-removed-and-repair-warn-once.md)

## Working style / feedback — [working-style](working-style.md)
- 🔴🔥**I VALIDATED WITH A WEAKER COMMAND THAN CI** → [ci-command](reference_validate-with-the-command-ci-actually-runs.md). 🔑**seed the way the APP creates a thing; check the app HAS the problem first.**
- **PROGRAMME MODE = DELEGATE EVERYTHING** → [delegate](feedback_orchestrate-by-delegation.md) · **ALL CODE IS ENGLISH** → [english-code](feedback_english-code-and-portaliq-owns-message-box.md) ⚠️**a property OR value rename is a DATA MIGRATION** · 🔴**"ALL PRE-EXISTING DEBT" SCOPES TO THE REPOS THE TASK TOUCHES** → [scope-debt](feedback_scope-debt-to-the-repos-you-are-changing.md).
- [build=implement](feedback_build-means-implement-not-file-issues.md) · [UI not API](feedback_test-through-ui-not-api.md) · [fix pre-existing](feedback_always-fix-preexisting.md) · [→ADRs](feedback_architectural-decisions-belong-in-adrs.md) · [Vue→nc-vue](feedback_vue-logic-in-ncvue.md) · [more](working-style.md#moved-from-the-index)
- 🔴🔥**A LOST FETCH RACE PERMANENTLY HID EVERY SCALAR FIELD** → [detail-race](reference_a-lost-fetch-race-permanently-hides-a-widget.md): `CnDetailPage` materialises its body ONCE gated on the OBJECT, so when `fetchObject` beat `fetchSchema` the Data widget was filtered out for good (Related has no such guard — hence title+Related, no fields). Fixed nc-vue#726. 🔑**when one sibling widget renders and the other never does, diff their GUARDS before diffing the data** · ⚠️**for a race, ONE run proves nothing either way.**

## `editOpensDetail`: Edit NAVIGATES, it does not open a modal (2026-08-29)

`@conduction/nextcloud-vue` (measured 2.23.0, live from `^2.22.1`) sets
`editOpensDetail = true` **by itself** for any index page that has a matching
`type:"detail"` page for the same register+schema. The app sets nothing. The
rationale is in the library's own source: the modal renders the schema's flat
scalars only, so on a record that composes anything — a case type's statuses,
results, roles — it is *"not merely a duplicate surface but one that cannot
express the record"*.

So a row's Edit action goes to the detail page. Two ways to drive it in E2E:

- `[data-testid="cn-detail-page-edit"]` in the detail header → opens the modal
  (dossiq and zaakafhandelapp#516 both use this; tolerant shape: try the dialog
  first, fall back to the header button).
- `CnObjectDataWidget` in-place editing: `role="button"` +
  `aria-label="Click to edit <label>"`, then an NcTextField committed with
  **Enter** (Escape cancels). The commit tick is icon-only with no accessible
  name, so Enter is the reliable affordance.

⚠️ Any spec asserting an edit MODAL from an index row is asserting a retired
flow. It fails with `getByRole('dialog')… element(s) not found` while the
snapshot shows the detail page.

🔴 **`node_modules` in this workspace is routinely BEHIND what CI installs** —
2.19.0 locally vs `^2.22.1` resolved in CI. Reading the local copy to explain a
CI failure measured the wrong version twice in one session (`onEdit`, and
`@nextcloud/prettier-config`, which was not installed at all). `npm pack` the
version the caret actually resolves to.

## An inert OR filter passes until someone adds seed data (2026-08-29)

**A `fetchCollection` filter whose key is not a real schema property does not
narrow anything** — OpenRegister's MagicSearchHandler classifies any key that is
not exactly `@self`, not `_`-prefixed and not a reserved context param as an
OBJECT-FIELD filter, so a non-property either yields `applyObjectFilters()`
appending `1 = 0` (empty on a healthy HTTP 200) or is simply not applied.
`decidiq`'s `src/views/LiveMeeting.vue:560` carries the canonical write-up,
including *"do not 'restore' the dotted `@self.` form"*.

🔑 **Filter on the schema's OWN property.** `agenda-item` is scoped with
`{ meeting: id }` because `meeting` IS AgendaItem's property. A relation
submitted as a bare uuid is materialised by OR into `@self.relations`, but that
materialised path is NOT filterable.

🔴 **The failure mode is delayed and looks like someone else's bug.**
`VotingRoundPanel` scoped rounds by `'relations.motion'`, which `VotingRound`
does not declare (its only link is `decisionStage`). The filter had never
worked — but the E2E's own round was the only row in the register, so
`open || recent` picked it and the test was green for months. The moment
decidiq#957 seeded three voting-rounds, the panel started showing a SEEDED
round: `Simple majority … base: 0` where the test seeded
`qualified-majority-three-quarters` with base 10.

So the green was **an accident of an empty table**, and the real defect is
user-facing: a motion's voting panel can display a DIFFERENT motion's round.

🔑 A filter that has never had a second row to exclude has never been tested.
Seed data is what audits it. See [[a-fake-validates-the-query-you-wrote]] and
[[the-link-lives-on-the-child-not-the-parent]].

## A leaf `$ref` needs a SCHEMA, and OR's entities are not schemas (2026-09-03)

🔴🔥 **A property written `{"format": "uuid", "$ref": "organization"}` resolves
against a SCHEMA.** OpenRegister's Organisation, User and Group are ENTITIES.
So an app that wants to reference an organisation from a record has nothing to
point at, and declares its own `organization` schema instead — which is the
whole reason `organization` is a cross-app slug collision (opencatalogi +
stackiq), not carelessness.

🔑 **The fix is a virtual schema, and OR already had the pattern twice.**
`nc-user` and `nc-group` are read-only projections on the always-available
`directory` register: a row in `NcEntitySemanticMap`, properties in
`SeedDirectoryVirtualSchemas::SCHEMA_PROPERTIES`, an `ObjectSourceProvider`, and
DI + provider-list registration. `nc-organisation` was added the same way
(openregister PR #3363).

**`RenderObject` already resolves a `$ref` into a virtual schema** through the
`ObjectSourceRegistry`, so nothing new was needed on the read path. Measured:
`publication.organization` repointed to `{"$ref": "nc-organisation"}` returns
the raw uuid plain and inlines the organisation under `_extend[]=organization`.

⚠️ Three traps found building it:

1. **`method_exists()` is FALSE for an Entity's magic accessors.** A projection
   built with `method_exists($org,'getName')` before calling the getter would
   have shipped carrying nothing but an id — a schema that resolves, returns
   objects, and is empty. Read `jsonSerialize()` instead.
2. **`ensureSchema()` never UPDATES an existing virtual schema**, by design. A
   property added to `SCHEMA_PROPERTIES` does not reach an instance that already
   seeded it. Any later property change needs its own migration.
3. **The provider's projected list and the seeder's declared properties are two
   lists that must agree.** Declared-and-not-projected reads as permanently
   empty; projected-and-not-declared is discarded by the store silently. Assert
   it mechanically rather than by eye.

## Moved out of the MEMORY.md index 2026-09-08

The index hit its size budget. These entries are verbatim what it used to say; the linked reference file is always the fuller account.

- 🔴🔥**A NAV GROUP'S CHILDREN IGNORED THEIR `order`** → [nav-child-order](reference_a-nav-groups-children-ignored-their-order.md). ✅nv#990. 🔑the local nc-vue checkout is NOT what apps run; verify the installed dist.
- 🔴**ESLINT-CLEAN IS NOT PRETTIER-CLEAN**; apps run BOTH → [eslint-vs-prettier](reference_eslint-clean-is-not-prettier-clean.md). 🔑prettier FIRST, then eslint.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (140)

- [[build-on-nextcloud-security-not-our-own]]: Ruben: trust Nextcloud's security capabilities more than our own; build explicitly on Nextcloud auth, sessions, CSRF, groups, sharing, ICrypto, ICredentialsManager and IThrottler, and never add a parallel mechanism
- [[cli-detection]]: Avoid deprecated Nextcloud \OC::$CLI accessor — use PHP_SAPI === 'cli' instead
- [[demo-stacks-run-fast-production-images]]: Demo stacks (workspace-demo, any online demo) must run Nextcloud's fast production setup, not demo or dev images; same setup the checker benchmark measures
- [[hydra-crashes-to-needs-input]]: Hydra pipeline design rule — when a review/build container exits non-zero without a verdict, escalate to needs-input rather than retrying; visibility over silent recovery
- [[hydra-reset-sequential]]: When resetting a Hydra issue to re-run reviews in the no-loop architecture, set ONLY code-review:queued — security-review:queued gets auto-added by handle_completions after code review completes
- [[hydra-review-labels]]: Add ready-for-code-review and ready-for-security-review labels to PRs to trigger automated Hydra pipeline reviews
- [[openregister-read-audit-on-by-default-and-cheap]]: OpenRegister read auditing stays on by default (opt-out per schema) but must cost at most ~2 ms; read-only audit commits may skip synchronous commit (Ruben, 12 Dec 2026)
- [[orchestrate-by-delegation]]: In agent-managed programmes, delegate ALL production and investigation work to (sonnet) agents; the orchestrator only judges, sequences, and merges
- [[scope-debt-to-the-repos-you-are-changing]]: all preexisting debt is done" scopes to the repos the task already touches — not fleet-wide; a broad goal line is not a licence to enter every repo
- [[thematiq-sets-inherit-and-stay-token-first]]: Ruben 16 Dec 2026 - thematiq gets real set inheritance (extends -> parent tokens/overrides/dark first, child holds deltas); conduction-new stays directly on NL Design; per-set CSS consolidated into shared token-driven rules
- [[vue-logic-in-ncvue]]: Vue/UI components and behavior should primarily live in @conduction/nextcloud-vue, not per-app. Fix bugs upstream in the library, not by duplicating components or styles in individual app repos.
- [[a-body-widget-short-circuits-the-typed-page-component]]: nc-vue's schema documents page-level widgets[] as PREFERRED, but only config.widgets reaches the typed page component — the app that followed the documented advice got the broken layout
- [[a-caldav-write-skips-the-scheduling-plugin-so-no-invitation-is-sent]]: Writing an event straight through Nextcloud's calendar backend creates it only in the organiser's calendar; the CalDAV scheduling plugin (iTIP) does not run, so attendees get nothing
- [[a-config-key-no-component-reads-is-a-comment]]: A manifest/config key that no component accepts as a prop renders NOTHING and errors NOTHING — 31 related-object lists across 20 shillinq fragments were dead because the key was `relatedLists` and the prop is `relatedCollections`
- [[a-flag-set-but-never-read-is-a-comment-not-a-guard]]: CnDetailPage set sidebarSeeded and never read it, so the 'seed open only once' paragraph described behaviour the code did not have — the detail page reclosed its own sidebar on every hydration sync, and three e2e specs grew retry scaffolding around it
- [[a-get-notification-action-is-a-background-request]]: Nextcloud's notifications app opens a page only for action type WEB; GET is sent as XHR and the notification is removed, so a "open the form" button silently does nothing
- [[a-hermiq-agent-on-nextcloud-assistant-text2text-has-no-tools]]: Running a hermiq agent through Nextcloud Assistant (provider nextcloud, core:text2text) gives generation only: text2text carries no tool contract, hermiq can be picked to serve itself, integration_openai rejects every model when the endpoint lists none, and several hermiq paths silently dropped the agent's provider or model
- [[a-lost-fetch-race-permanently-hides-a-widget]]: CnDetailPage materialises its body ONCE, gated on the object arriving — so when fetchObject beat fetchSchema, the Data widget was filtered out forever and every scalar field vanished, intermittently.
- [[a-manifest-api-call-action-allows-only-post-or-put]]: A manifest api-call action accepts only POST or PUT (Ajv rejects GET); a download or export GET must be a navigate action
- [[a-manifest-key-the-library-declares-but-does-not-render]]: nc-vue 2.31.1 validated headerActions[] and nav child order in its schema and ignored both at runtime; the schema is not the implementation
- [[a-nav-groups-children-ignored-their-order]]: CnAppNav sorted only top-level menu items; a group's children rendered in reverse manifest order while their declared `order` was silently ignored. Fixed 2026-09-04.
- [[a-nextcloud-dashboard-widget-can-be-registered-under-a-synthetic-service-name]]: Nextcloud registers dashboard widgets by class-name string, but that string is resolved through the app's DI container first, so one IWidget class registered N times under synthetic service names yields N native dashboard widgets generated from data
- [[a-portal-request-has-no-user-so-il10n-follows-accept-language]]: On a public portal request there is no Nextcloud user, so a leaf app's IL10N falls back to the browser's Accept-Language; setting Nextcloud's forceLanguage request parameter for the duration of the call makes it speak the portal's language
- [[a-portal-with-only-digid-sign-in-shows-an-empty-site]]: A portaliq portal whose sign-in modes are DigiD only serves visitors an empty website; every portal declaration must list the public mode first
- [[a-runtime-file-in-the-app-folder-fails-the-signed-release-integrity-check]]: An app that writes into its own app folder at runtime triggers Nextcloud's code integrity warning (EXTRA_FILE or INVALID_HASH) on a signed release, and a dev clone can never show it because unsigned apps skip the check.
- [[a-service-worker-in-a-nextcloud-app-gets-the-wrong-scope-and-caches-the-token-fragment]]: In a Nextcloud app, Service-Worker-Allowed built from linkTo() names the /custom_apps/ file path so the worker never registers, and a worker that keys its cache on a navigation's request.url stores the #token= fragment (a full JWT) in Cache Storage
- [[a-stub-never-fires-when-the-real-class-is-cloned]]: App CI clones openregister at ref development, so a class_exists()-guarded stub never applies — extending a shared class is a cross-repo merge-ORDER dependency
- [[adr036-kind-agnostic-slot-resolver]]: Post-nextcloud-vue#459, CnPageRenderer's slot/actions/section name resolution accepts ANY kind from the v2 registry; only page.component + page.sidebarComponent still require kind:\"page\
- [[an-app-formatter-may-not-shadow-a-nc-vue-built-in-and-an-old-lock-hides-board-fixes]]: nc-vue 2.151 added a built-in `isoDuration` and an app formatter of the same name is refused; and pipelinq locked nc-vue 2.117.0 so no board-look fix reached it.
- [[an-app-shipping-guzzle-8-breaks-every-outgoing-request]]: An app whose vendor/ ships its own guzzlehttp/guzzle (stackiq had ^8.2) shadows Nextcloud's Guzzle 7; NC 34 sets CURLOPT_HTTP_VERSION and Guzzle 8 throws, so EVERY outgoing HTTP request on the server fails (PDOK proxy, webhooks, appstore)
- [[an-apps-own-widget-on-a-card-surface-draws-bare-unless-its-registry-entry-asks-for-the-card]]: A consumer-registry widget placed in a detail side column or a tab stack renders without card or title; nextcloud-vue #1748 makes the titled card opt-in with chrome: 'card' because wrapping by default doubled 20 existing placements.
- [[an-autowired-boot-service-on-php84-is-a-lazy-ghost-that-throws-twice]]: On Nextcloud 34 with PHP 8.4 an autowired service is built as a lazy ghost; if a constructor argument fails to resolve, ExceptionSerializer calls get_object_vars() on the half-built ghost, re-enters the initializer and throws a second time out of the catch, so register boot-time services as closure factories
- [[an-endpoint-source-page-must-set-its-own-sourceconfig]]: CnPageRenderer fills sourceConfig with the whole page config when none is set, so a page using entitySource 'endpoint' has to declare sourceConfig itself.
- [[android-autofill-service-traps-that-offer-nothing]]: Two Android AutofillService traps that make the service silently offer nothing: SaveInfo's NEVER button style throws below Android 11, and an opaque unlock activity makes Android expire the fill response
- [[anon-rate-limit-also-caps-signed-in-users]]: Nextcloud applies #[AnonRateLimit] to signed-in users too when the method has no #[UserRateLimit], so a limit meant for anonymous callers stopped editors with a 429 after 30 file uploads
- [[anonymiq-is-a-standalone-python-service]]: anonymiq is a standalone Python FastAPI service (Helm + Argo CD, uv/pytest/ruff/mypy), not a Nextcloud app or ExApp; its repo has GitHub Actions disabled, no Makefile and no openspec-sync, and auth changes must follow openregister sending credentials
- [[app-image-url-custom-apps]]: Hardcoded /apps/<app>/img/ URLs 404 when app served from custom_apps; use IURLGenerator::imagePath
- [[app-versions-app]]: App Versions (id app_versions) — own Codeberg repo, reuses NC installer internals, psalm-stub + deploy gotchas
- [[apphost-nav-route-infoxsd]]: AppHost (ADR-040) engine-namespaced controller routes have backslashed route names that fail the App Store info.xsd — register nav in PHP, not info.xml
- [[authorizedadminsetting-299-and-local-stub]]: The
- [[carddav-update-needs-the-card-uri]]: Nextcloud's address book createOrUpdate only updates a card when given its URI; with just the UID it tries to create a new card and CardDavBackend refuses (\"VCard object with uid already exists\"), so every write-back to an existing contact failed
- [[cross-app-leaf-render-vue-major-bound]]: ADR-019 cross-app integration-leaf RENDER is Vue-major-bound — a sibling app's SFC tab/widget crashes under a different-major host Vue; fix = mount(el,props) escape hatch
- [[dashboard-custom-widget-slots-placement]]: nc-vue manifest dashboard custom-widget slots map must be page-top-level (page.slots), not config.slots, or every widget shows \"Widget not available\
- [[dashboard-daterange-and-gate-conventions]]: CnDashboardPage dateRange wiring recipe + Vue 2.7 inject-ref gotcha + gate-7 @no-admin-idor-exempt tag + gate-15 self-ref FP fixed
- [[detail-page-widget-resolution]]: How manifest detail-page widgets resolve (two render paths), killing double-data/metadata-card, and the dev-env JS cache gotcha
- [[docudesk-report-pipeline-for-manifest-apps]]: How a pure OpenBuild manifest app generates DocuDesk PDF reports (listRefs + api-call payload/download) — built + E2E-verified 2026-07-23/24 for spectr app reports
- [[dossiq-case-page-lives-in-menu-layout-simple]]: The dossiq case page a user sees (tabs, side column, cards) is the simple-profile overlay in src/menu-layout.simple.json, not CaseDetail in src/manifest.json; edit there, and patch-replace keys only.
- [[dossiq-runs-on-openregister-not-nextcloud-tables]]: Pitch trap: dossiq's data layer is OpenRegister and its code has no Nextcloud Tables reference; its visual flow editor is specified but not built, while the CMMN engine is in the code despite the register saying specified.
- [[eslint-clean-is-not-prettier-clean]]: Fleet apps run eslint AND a separate prettier --check; passing one says nothing about the other, and only CI fails.
- [[euro-office-documentserver-traps]]: Euro-Office (ONLYOFFICE fork) in dev: image tags need a v prefix, data path uses a hyphen, HTML sources lose SVG charts, OCP conversion cannot request PDF/A
- [[exapp-wrappers-removed-and-repair-warn-once]]: openklant/opentalk/openzaak/valtimo removed from dev env (2026-08-21); repair steps must not re-warn forever about unchangeable conditions; NC volume keeps empty mountpoint dirs; hermiq phpunit runs in-container, scholiq standalone
- [[feature-inventory-by-abstraction]]: Feature audit across OpenRegister, nc-vue, Nextcloud, nldesign — 102 features mapped to their abstraction provider
- [[fleet-mcp-adoption-lessons]]: Fleet-wide ADR-063 MCP adoption (13 apps, 2026-07-13) — the six load-bearing lessons, incl. the shadowing CORRECTION and three security findings
- [[hermiq-chat-latency-is-84pct-pre-llm-overhead]]: Measured 2026-07-29 — a hermiq chat turn took 59.2s of which the Claude CLI was only 8.0s; 49.5s is hermiq/OR work BEFORE the LLM is called. Plus two cli-mode bugs (stale broker cache, agent model passed to `claude --model`).
- [[hermiq-llm-runner-exapp-deploy]]: Deploying the hermiq-llm-runner AppAPI ExApp (Claude Max CLI): 4 real bugs it had never been run against live AppAPI; AppAPI 34 auth is base64 secret NOT HMAC
- [[hermiq-sidecar-egress-jail-optional-and-inactive]]: The hermiq-llm-runner egress jail could NEVER start (image sets USER node, so iptables is denied even with NET_ADMIN) and is the wrong control for CDN hosts anyway (pins IPs at boot; github.com rotation gave 2-in-3 clone failures at 135s each) — every test assertion about it was a grep over its source
- [[hydra-builds-the-completed-flow]]: hydra now builds code from a spec end to end — issue → agent edits a real checkout → commit → gates on its own diff → fixer pass → re-gate → pull request. The 33-node flow, what each fence does, and the four defects that only appeared when it was run.
- [[hydra-dep-check-states]]: Hydra supervisor dep-check distinguishes closed/open/missing/error — only 'open' really blocks; 404'd issue refs (migration artefact) treated as merged
- [[hydra-forge-config-never-crossed-container-boundary]]: hydra's dev-run.sh validated secrets/.env then never sourced it, and no dispatcher forwarded HYDRA_FORGE — so every container talked to codeberg and sent the GitHub PAT there
- [[hydra-full-chain-first-run-findings]]: First complete builder→reviewer→security→applier run (2026-07-29) — the chain worked and found three bugs in itself, two of which made stages pass without checking anything
- [[hydra-gates-vendored-contract-shadows-the-real-one]]: conduction/hydra-gates claims the OCA\\OpenRegister\\Contract\\ namespace in its composer autoload, so a vendored copy in ANY of 9 apps shadows openregister's real contract at runtime — patchObject() is missing from the surface consumers bind to
- [[iconfig-getappvalue-returns-sensitive-app-config-still-encrypted]]: Nextcloud's legacy IConfig::getAppValue returns an app config value stored as sensitive without decrypting it; read it with IAppConfig::getValueString, or every HMAC check compares against ciphertext (portaliq signing secret, 401 in six apps, Oct 2026)
- [[il10n-l-turns-a-datetimeimmutable-into-1970]]: Nextcloud 34 IL10N::l() handles only a mutable DateTime; a DateTimeImmutable is cast to int and prints 1 January 1970, and an IL10N test double that calls format() hides it
- [[l10n-runtime-json-and-dynamic-key-blindspot]]: CORRECTED: apps fetch l10n JSON at runtime BUT it 404s on allowlist installs, so l10n/*.js is the path that actually works; 4 fleet apps shipped zero .js. Also: static t()-scanners miss t(app, VARIABLE)
- [[launchpad-openbuild-widget-parity]]: LaunchPad keeps its OWN widget registry (constants/widgetRegistry.js); OpenBuild lists nc-vue's dashboardWidgetRegistry — parity = add entries to LaunchPad's, importing nc-vue renderers/forms
- [[manifest-schema-ref-must-be-slug]]: Manifest schema refs resolve by SLUG — multi-word PascalCase keys silently break the page at runtime
- [[manifest-settings-version-info-widget-unavailable]]: CnSettingsPage 'version-info' widget renders \"Widget unavailable\" unless the DEPLOYED nc-vue beta actually ships it
- [[manifest-v2-renderer-chrome-gap]]: nc-vue v2 manifest body-widgets path renders a bare CnWidgetGrid (no page title/padding, 4px gap) in beta.111 AND local lib — petstore bridge-widget recipe + deploy/cache gotchas
- [[movie-music-is-synthesised-by-score-mjs]]: There is no 'background music skill': all film sound is synthesised in code by design-system scripts/films/score.mjs (a 128 BPM bed plus cues, -14 LUFS). Demo movie bodies were 'clicks over silence' until a movie.json music option (7 Dec 2026, op-connect first).
- [[named-arg-on-a-variadic-breaks-qb-select]]: $qb->select(selects: '*') — a named argument on a VARIADIC param becomes a string-keyed array, so core's $selects[0] unwrap never fires; 174 sites in launchpad, one of them functionally broken
- [[nc-activity-always-writes-the-stream-settings-only-gate-mail-and-push]]: Nextcloud Activity 7 writes every event to the stream; the per-type user settings only switch mail and push, so an opt-out cannot stop an oc_activity row
- [[nc-duplicate-route-name-collision-needs-postfix]]: Two NC routes with the same controller#method generate the same internal route name — the later silently displaces the earlier; fix with 'postfix
- [[nc-immutable-cache-bust]]: NC's ?v= buster is md5(info.xml <version>) and is STRIPPED ENTIRELY when debug=true — while .htaccess still caches un-busted assets 6 months. ROOT-CAUSED + fixed fleet-wide in dev-up.sh 2026-07-12.
- [[nc-instance-caches-the-app-store-catalogue-for-an-hour]]: A Nextcloud instance caches the App Store catalogue in appdata for 3600 s (900 s when unstable releases are allowed), so a freshly published version shows on apps.nextcloud.com but not on the instance; pre-releases need the beta channel
- [[nc-notification-icon-absolute-url]]: NC Notification::setIcon() only accepts absolute http(s) URLs; the Manager's deprecation warning hides the real exception — instrument prepare() to see it
- [[nc-vue-page-views-and-per-view-layouts]]: nc-vue page views (2.67+): dashboard and detail pages take config.views with a switch, ?view= in the URL, per-user layout per view under dashboard-layout.<page>.view.<view>; the Edit button only appears with config.allowEdit, and view widgets are invisible to code that only reads config.widgets
- [[nc-vue-setup-wizard-manifest-contract]]: nc-vue setup wizard contract (2.65 to 2.71): choice step `loadAction` loads per card, `requires` makes an optional step not-applicable when its app is missing, `setup.dismissAction` records a close on the server, and /api/setup/status must report exactly the manifest's step ids
- [[ncvue-before-2-64-kebab-cases-camelcase-schema-slugs]]: nextcloud-vue 2.60 to 2.63 rewrote a camelCase schema name in an object source (statusType) to kebab-case (status-type), so OpenRegister answered 404 and the widget showed 'Could not load'; fixed in 2.64.0, capitalised names (learniq) got a fallback later
- [[ncvue-cndatatable-universal-list-widget]]: CnDataTable is the universal list/table widget — hideHeader +
- [[ncvue-cnindexpage-open-modal-and-api-call-bulk-actions-reach-nothing]]: In nextcloud-vue 2.57.1 a CnIndexPage bulk action of kind open-modal is never forwarded to the modal host, and a bulk api-call is not dispatched by the library either; wire them as handlers
- [[ncvue-cnmapwidget-barrel-and-lazy-chunk]]: nc-vue CnMapWidget pitfalls — missing from the main barrel; needs center+layers+publicPath to render in a consuming app
- [[ncvue-config-token-currency-crash]]: nc-vue widgets must resolve @config.* format tokens before Intl.NumberFormat or currency crashes
- [[ncvue-dashboard-chrome-and-build-alias]]: CnWidgetWrapper chrome=nc-dashboard variant matches native NC dashboard; CRITICAL launchpad webpack reads ../nextcloud-vue/src (NOT node_modules dist)
- [[ncvue-dashboard-statsblock-datasource-bug]]: nextcloud-vue dashboard stats-block dataSource bugs — useDataSource getter-form fix now COMMITTED locally (2026-06-12); register-membership drift is the other silent-0 cause
- [[ncvue-detailpage-editable-forwarding-and-hermiq-import-mismatch]]: CnDetailPage content.editable must be forwarded on the type:data widget path; hermiq register-import breaks on OR unstable.15
- [[ncvue-getcollection-returns-envelope-not-array]]: objectStore.getCollection() returns the paginated ENVELOPE {results,...}; mapping it as an array throws and silently blanks the UI
- [[ncvue-header-actions-ignore-combined-conditions-and-show-while-pending]]: On a nextcloud-vue detail page the header action bar evaluated visibleWhen differently from the general condition checker: a combined condition was ignored, and an action shows while its server-side visibility check is still pending
- [[ncvue-icon-browser-url-icon-injection]]: CnIconBrowser url-icons (NL Design sets) had no injection channel, so they could never appear in widget config forms; fixed with cnIconUrlGroups + lazy RVO
- [[ncvue-manifest-app-ui-gotchas]]: Reusable gotchas building nc-vue manifest-driven app UIs (index kind, tools endpoint, NC local-address guard, setup* gitignore)
- [[ncvue-manifest-keys-that-parse-and-do-nothing]]: index config.rowRoute parsed, validated and did NOTHING; plus the well-in-a-well the \"no header ⇒ no card\" rule forced, and the KPI value that ellipsised instead of its caption
- [[ncvue-object-reference-form-fields]]: Relations between schemas didn't work in forms: fieldsFromSchema DROPPED type:object $ref props (field never rendered), and normalizeRef passed the JSON-Pointer $ref through as the schema id (picker queried '#/components/schemas/cow' → empty dropdown). Fixed ncvue#200 → beta.203.
- [[ncwidget-callback-arg-shape-fix]]: nc-vue CnNcWidgetWidget passed wrong 2nd arg to NC dashboard callbacks → all callback widgets rendered empty; fixed to { widget }
- [[nextcloud-34-ignores-an-uploaded-favicon]]: Nextcloud 34 always regenerates the favicon and touch icon from the instance logo even when a favicon is uploaded; thematiq links the set favicon itself (PR #1408); fixed upstream in 35
- [[nextcloud-assistant-rbac-is-appapi-impersonation-with-no-scopes]]: Nextcloud Assistant (NC 35, assistant 4.0.0, context_agent 2.8.0) enforces access by AppAPI impersonation with a god-credential app secret and no scopes; its MCP client is one global outbound config with no per-user auth, and its skills API projects frontmatter on list but not on load
- [[nextcloud-core-rejects-any-basic-header-with-a-colon]]: Nextcloud core base64-decodes every Authorization: Basic header before routing; if it contains a colon it tries a login and answers 401 for any app route, so external Basic tokens (cmi5) must be wrapped
- [[nextcloud-di-passes-null-to-optional-constructor-params]]: Nextcloud's DI container passes the default null to an optional nullable constructor parameter (?ICacheFactory $x = null) instead of resolving it, so a cache that looks wired never stores anything
- [[nextcloud-mail-takes-no-custom-headers-from-other-apps]]: An app sending through a user's Nextcloud Mail account cannot add headers such as List-Unsubscribe (RFC 8058); only OCP IMailer can, and it sends via server SMTP outside the user's Sent folder (checked 10 Oct 2026)
- [[nextcloud-native-ai-does-not-replace-hermiq-and-openregister]]: Research of 1 Dec 2026 on moving our AI to Nextcloud's own: it has RAG, an agent and MCP, but no group ACLs, per-agent grants or tool-call audit; advice is to keep hermiq and OpenRegister and make Nextcloud's agent one more client
- [[nextcloud-ocs-cloud-users-returns-nothing-to-non-admins]]: Nextcloud's /ocs/v2.php/cloud/users returns an empty list to anyone who is not an admin or subadmin, so a member picker built on it finds nobody for ordinary users and every admin-run test passes
- [[nextcloud-public-calendar-api-creates-but-cannot-update-a-vtodo]]: From an app, Nextcloud's public calendar API can create a calendar object but cannot update or delete one or create the app's own list; updating needs the non-public CalDavBackend behind class_exists
- [[nextcloud-registration-app-as-the-portal-sign-up-door]]: Nextcloud's Registration app (3.0.0 for NC 32 to 34, 3.1.0 needs NC 33+) is the sign-up door for portal residents: it puts new accounts in one group, cannot redirect after activation, forbids + in login names, and a plain new user can reach far more of cloud. than a resident should
- [[nextcloud-user-search-omits-the-searcher]]: Nextcloud's user autocomplete never returns the person searching, so a user picker built on it cannot assign a task to yourself; nc-vue pickers now add the signed-in user when it matches
- [[npm10-cannot-ci-an-npm11-lock-and-setup-node-ships-npm10]]: A lockfile written by npm 11 makes npm ci fail on setup-node's node 22 (which ships npm 10) with "Missing X from lock file" — reproduce with npx npm@10 ci --dry-run
- [[openbuild-app-composition-and-export]]: What an OpenBuild application binds, what its export carries, and the agent→app edge that already exists (agent.applicationSlug)
- [[openbuild-app-type-model-and-ncvue-wizard]]: OpenBuild app-type model (virtual vs hybrid) + nc-vue canonical wizard component
- [[openbuild-builder-hosts-and-datasources]]: OpenBuild has TWO builder hosts; in-app pages editor needs dataSources; dev browser-cache gotcha
- [[openbuild-detail-grid-and-data-config]]: OpenBuild detail page = adjustable GridStack body (Data+Related defaults), unified per-property data config across widget + edit modal, tabbed Related widget
- [[openbuild-edit-flows-ui]]: OpenBuild Edit-flows UI (CnEditFlowsModal) authoring x-openregister-flows + the flow engine's live-verify and unit tests
- [[openbuild-onboarding-editors]]: OpenBuild UI editors for setup wizard / walkthrough / support, and the virtual-app support-dialog fail-closed gotcha
- [[openspec-requirement-header-form]]: OpenSpec delta parser only recognizes \"### Requirement: <name>\" headers; \"### REQ-NNN:\" silently yields zero deltas
- [[plural-l10n-strings-need-the-per-app-extractor-fix]]: Fleet l10n build scripts are per-app copies with no canonical source; keepiq #956 fixed plural extraction (`_singular_::_plural_` entries seeded per locale) and the same broken script remains in about 14 other apps.
- [[procest-dashboard-kpi-and-schema-gotchas]]: V2 manifest widgets[] bypasses CnDashboardPage (no header/title/actionsComponent) — pipelinq-style KPI dashboards need config.widgets+layout+slots; procest case schema stores statusHistory/activity/geometry as JSON-encoded STRINGS
- [[readonly-drops-the-field-from-the-create-form]]: marking a REQUIRED schema property readOnly breaks object creation — nc-vue's field pipeline drops readOnly props from the form dialog, so the payload omits a required field
- [[readonly-has-no-backend-bypass]]: OpenRegister enforces schema readOnly:true inside saveObject() with NO bypass for backend callers — so marking a lifecycle status field readOnly breaks every transition
- [[registerbuiltindashboardwidgets-tree-shake-widget-not-available]]: A consumer app that never calls registerBuiltinDashboardWidgets() renders EVERY nc-vue registry widget type as \"Widget not available\" — silently, no console error
- [[registered-is-not-reachable]]: Nextcloud advertises a TaskProcessing provider whether or not its backend is reachable — and a published docker port is silently inert on an internal:true network
- [[released-packages-shipped-without-src-manifest-json]]: Until .github#832 (2026-10-09) the shared release rsync dropped all of src/, including src/manifest.json, so on store installs OpenRegister's deep-link registry was empty and every notification link fell back to a dashboard; a git-checkout instance hides this
- [[response-cachefor-needs-the-server-container-in-a-unit-test]]: Calling cacheFor() on a Nextcloud Response inside a controller unit test fails because it resolves a service from the server container; thematiq's new asset endpoints set a plain Cache-Control header instead so the contract test could run.
- [[rijkshuisstijl-is-colours-type-and-spacing-only]]: The Rijkshuisstijl may be used as colours, type scale and spacing only: logo, beeldmerk, wordmark and RijksoverheidSans are reserved for the central government, so thematiq's set and the /screens example carry no logo and fall through to Fira Sans.
- [[schema-icon-in-search-and-editor]]: Schema MDI icon now renders in NC unified search results + is settable in the OpenBuild schema editor Configuration tab
- [[scholiq-market-gap-wave-mechanics]]: Pipeline gotchas from the 15-change opsx build wave across 4 Codeberg repos (2026-07-12/13)
- [[settings-foldout-mechanism]]: Reusable menu-layout.json#settingsSection mechanism that moves config items into NC's settings foldout (the bottom-left gear), live in shillinq/pipelinq/procest
- [[settings-footer-version-lags-one-release]]: @nextcloud/vue's settings dialog footer prints the build-time global appVersion; apps defined it from package.json (pipelinq showed 0.1.0) and the release workflow bumps info.xml after the build, so use nc-vue's appVersionDefine with a `version` initial state
- [[settings-registry-global-blank-pages]]: One app's broken admin-settings registration returns empty 200 for EVERY settings page instance-wide
- [[setup-wizard-cascade-suggest-and-shillinq]]: CnSetupWizard abstract cascade/suggest choice features + double-Next fix + shillinq/pipelinq Phase-D adoption + seed-perf gotcha
- [[setup-work-in-boot-runs-every-request]]: ADR-076 + hydra gate 59: setup work in Application::boot() runs on EVERY request; DocuDesk's config import cost ~28% of every request because its version gate key was never written
- [[shillinq-financial-dashboard-v2]]: Financial-insight dashboard (PR
- [[shillinq-manifest-base-wins-and-anglicization]]: shillinq manifest architecture — base manifest.json wins over fragments for label/icon/order; how the menu was anglicized + bank-import moved to Settings
- [[spreed-bot-lifecycle-four-silent-traps]]: Four silent traps when driving spreed's Talk bot lifecycle from an app — unique-secret index, swapped BotUninstallEvent args, numeric getSchema(), and OR's soft delete arriving as an update.
- [[stale-node-modules-green-build-broken-app]]: A node_modules drifted from package-lock produces a GREEN build of a dead app, and CI structurally cannot see it
- [[talk-bot-bridge-gotchas]]: Nextcloud Talk in-process bot bridge: object.content is a JSON envelope not text, bg jobs have no session (Anonymous RBAC refusal), and event-driven != async in NC
- [[text-widget-markdown-and-unified-modal]]: launchpad text widget now uses nc-vue's existing CnMarkdownEditor + unified add/edit modal (one modal, content+formatting+chrome)
- [[the-box-serves-a-branch-that-predates-your-merge]]: A preflight/validate refusal on the shared :8080 box can mean the CONTAINER is behind, not that the document is wrong — openregister was bind-mounted at another session's branch that did not include development.
- [[thematiq-hand-authored-dark-block-in-a-token-set]]: A hand-designed dark mode for a thematiq token set cannot live as a `@media (prefers-color-scheme: dark)` block in css/tokens/<id>.css even though DarkPaletteService documents that path: the whole-file readers take its values as the LIGHT ones and the browser applies it over an explicit light theme. conduction-new (30 Nov 2026) ships a hand-edited css/tokens/dark/<id>.css whose header hash matches the light file, so the nightly generator skips it; `--force` would erase the design.
- [[thematiq-token-sync-and-new-set-checklist]]: thematiq's nightly token sync timed out every night 10 Oct to 17 Nov 2026 (one failing set sent it into a full-gate retry per set), every set change makes the golden fixtures and shell catalogue stale, and a NEW upstream set needs licence, restricted-list, licence-table and logo-allowlist entries the sync cannot decide.
- [[two-widget-registries-with-disjoint-vocabularies]]: nc-vue resolved widgets against two registries on three surfaces with three different orders — the same widget key silently became a different component, or none, depending on which page component rendered it
- [[validate-with-the-command-ci-actually-runs]]: Two fixes bounced in one night because I validated with a weaker command than CI uses — npm install instead of npm ci, and a plausible API seed instead of a UI-openable one
- [[verify-a-contract-against-the-tree-the-app-resolves]]: Before deleting a method_exists()/instanceof back-compat guard, find which file the app's autoloader actually maps the contract to — a sibling app's stub proves nothing
- [[walkthrough-engine-adr043]]: Abstract product walkthrough engine (ADR-043) — 3-change OpenSpec chain; change#1 (nc-vue engine) APPLIED+pushed,
- [[widget-defaults-cannot-heal-placed-widgets]]: A registry defaultContent change only reaches NEWLY added widgets — already-placed ones deserialise without the key, so the fix must live at render time.

<!-- MEMBERS:END -->
