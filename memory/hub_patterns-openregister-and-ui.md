---
name: hub_patterns-openregister-and-ui
description: "Product-code patterns: OpenRegister schemas, slugs, imports and queries, access control, manifest pages and nc-vue widgets, Nextcloud app wiring, silent failures in app code"
metadata:
  type: reference
  node_type: hub
  hub: patterns
  visibility: public
---

# Patterns: OpenRegister, manifests and app code

**Belongs here:** how product code (OpenRegister data and imports, manifest pages, nc-vue widgets, Nextcloud routes, DI and jobs) failed silently or behaved unexpectedly.

**Not here:** how a test or e2e run misreported it → [[hub_patterns-tests-and-e2e]]; build, lint, dependency and release mechanics → [[hub_patterns-ci-gates-and-tooling]]

## OpenRegister and Nextcloud pointers

- OR objects/API — [ObjectService](reference_or-objectservice-api.md)·[save roundtrip](reference_or-object-roundtrip-save-gotchas.md)·[relations](reference_or-relations-and-related-widget.md)·[org=UUID](reference_or-organisation-is-uuid-not-nc-group.md) · NC framework — [SecurityMiddleware](reference_nc-security-defaults.md)·[app-group vs @PublicPage](reference_nc-app-group-restriction-publicpage.md)·[cache-bust](reference_nc-immutable-cache-bust.md)·[NC34 icons](reference_nc34-icon-contrast-header-and-appstore.md).
- OpenCatalogi — [wizard](reference_opencatalogi-clean-install-wizard-blocker.md)·[DCAT-AP](reference_opencatalogi-publishing-dcat-model.md)·[literal-leak](reference_oc-mapping-literal-leak.md) · pipelinq — [email tab](reference_pipelinq-entity-sidebar-email-tab-gap.md)·[detail-grid](reference_pipelinq-detail-grid-and-rebuild-gotchas.md)·[history-router](reference_procest-history-router-widget-urls.md).

## Schemas, imports and registers

- 🔥🔥 [Register schema changes need FORCED import](reference_swc-register-changes-need-forced-import.md) — `importFromApp(force:false)` advances version WITHOUT applying.
### Two descriptors sharing a configuration identity mask each other (2026-08-28)

`ConfigurationService::importFromApp()` stamps `imported_config_<appId>_version`
plus a content hash. An app that ships **two** descriptors declaring the SAME
register slug — larpinq has `larpinq_register.json` and
`larpinq_mock_register.json`, both declaring `larpinq` — has them import under
one identity, so the second reads the first's hash and does nothing.

Symptom: `occ openregister:descriptors:list --app=larpinq --import=larpinq`
printed **`register "larpinq" imported.`** and seeded **0 of 30** demo objects.
The register carried the real descriptor's 11 schemas, not the mock's 10.

🔑 Give each descriptor its own configuration id (`<appId>.mock`). This rule was
already written down in `ImportMergeOperationRegister`'s docblock — *"a bump
here must not be masked by one of theirs"* — and not applied at the second site.
→ [[fixing-one-instance-of-a-defect-class]]

🔑 **The post-check must measure the THING, not the marker.** The check asked
whether a config version existed for the slug; for a mock that was already true
from the app's own install, so "imported" was returned over a no-op. Count what
landed and fail when a descriptor that declares objects seeds none.

🔴 **The unit tests could not have caught this** — they mock
`ConfigurationService`, so they validate the call, never its effect. Found only
by running the feature on a live instance. When a feature's whole value is a
side effect in another service, exercise it end to end.
→ [[a-mock-validates-your-fixture-not-your-sql]]

- 🔴🔥**A UNION TYPE `["string","null"]` DROPS THE WHOLE SCHEMA FROM THE IMPORT**: reimport returns success, schema stays stale, nothing at warn level → [union-drops-schema](reference_a-union-type-silently-drops-the-whole-schema.md). 🔑count schemas IN vs OUT (101→100).
- 🔴🔥**A MOCK-REGISTER IMPORT DUPLICATES EVERY SLUG; `$ref` RESOLVES TO THE MOCK** → [mock-duplicates](reference_a-mock-register-import-duplicates-every-schema-slug.md). 🔑grep the STRING; `where slug=… limit 1` is a coin toss.
- 🔴🔥**A `register.d` FRAGMENT KEYED ON THE TITLE OVERLAYS NOTHING**: stackiq's review moderation reached no schema for 8 months → [fragment-title](reference_a-fragment-keyed-on-the-title-overlays-nothing.md). 🔑assert on the MERGED register.
- 🔴🔥**A NEW SCHEMA PROPERTY IS NOT LIVE UNTIL `occ upgrade`**: the file said 1.2.0, the DB 1.1.0, so a bare filter on it returned ZERO and 3 e2e failed on a working tab → [prop-not-live](reference_a-new-schema-property-is-not-live-until-an-upgrade.md). 🔑lower `installed_version`, then upgrade.
- 🔴🔥**A 37-CHAR SLUG CANNOT BE REFERENCED**: OR relations are `varchar(36)`; "Imported 199", 198 landed → [slug-36](reference_a-37-character-slug-cannot-be-referenced.md). 🔑reconcile declared-vs-landed.
- 🔴🔥**THE DEMO SET SHIPPED 360 OF 360 REFERENCES DANGLING**, hidden because the IMPORT never landed either → [demo-dangling](reference_the-demo-dataset-shipped-360-dangling-references.md). 🔑count 4xx.
- 🔴**DEMO DATES = OFFSETS; a materialised field is CAUSED, not written** → [demo-offsets](reference_demo-fixture-dates-must-be-offsets-not-dates.md).
- 🔴🔥**A PROJECTION THAT ARRIVES *DISABLED* HIDES ITS OWN DEFECTS**: the e2e only checked it existed and was off → [disabled-projection](reference_a-disabled-projection-hides-its-own-defects.md). 🔑SEED files store names, STORED objects store uuids — read the running instance.

## Renames and slugs

- 🔴🔥🔥🔥 **A rename breaks every boundary where the name is a CONTRACT** — wire payloads, DB columns, `routes.php`, config keys, schema slugs, enum VALUES; **none caught by php -l/phpstan/psalm/phpcs**. 🔴 **the dangerous half of a VALUE rename is the READ** — a filter on the new value returns **null, not an error**. ⚠️ l10n: the checker reads `en.json`, NC loads `<lang>.js`. 🔴🔥🔥 **a `$ref` can name its target by BARE schema key** → [[bare-schema-key-refs-survive-a-slug-rename]] (5 dangling refs; valid JSON, no lint, the picker just comes up empty). 🔴🔥🔥 **a value carries a CASING CONVENTION as surely as a word** — 168 enum values in one map; 56 entries only recased an already-English token.
### A slug rename that misses one caller 404s the whole surface

buildiq renamed the `Application` schema's SLUG to `built-app`. `PageDesignerHost`
and `PermissionHistoryModal` were updated; `DashboardIndex`'s three calls were not,
so `/api/objects/buildiq/application` 404'd, `Promise.all` rejected, and **not one
dashboard tile rendered**.

⚠️ **The key and the title both stayed `Application`.** Grepping the class name finds
nothing wrong. Only the `slug` field moved, so the mismatch is invisible unless you
read that field specifically → [[openregister-drops-undeclared-properties-on-save]].

🔑 After any slug rename: `grep -rn "api/objects/<app>/" src/` and check every
literal against the register's declared slugs, not against the schema keys.

- 🔴🔥**AN APP-ID RENAME SILENTLY HID A BUTTON FLEET-WIDE**: nc-vue asked `useAppStatus('openbuild')`, id shipped as `buildiq`; no error, 0 buttons → [rename-lookup](reference_a-renamed-app-id-silently-hid-the-buildiq-button.md). 🔑the test seeded the same stale docblock assumption.
- 🔴🔥**A SCHEMA SLUG IS NOT UNIQUE ACROSS APPS**: `find(slug)` picked another app's `task` → [slug-not-unique](reference_a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema.md). 🔑scope by register.
- 🔴🔥**THE SCHEMA SLUG IS NOT THE SEED KEY**: `event`→`larping_event`, `Decision`→`decision`; a widget naming the KEY renders an EMPTY card, no error → [slug-not-key](reference_the-schema-slug-is-not-the-seed-key.md). 🔑buildiq is kebab for 3 of 4 and NOT the 4th.

## Queries, filters and data shape

- 🔴🔥**ONE NAME, THREE MEANINGS**: OR's `_limit` on 3 read paths → [or-limit](reference_openregister-limit-meant-three-different-things.md) · validator and executor each owning the grammar drift → [grammar-drift](reference_the-accepted-grammar-must-be-the-executable-one.md) · 4 layers agreed on a shape none produced → [four-layers](reference_four-layers-agreed-on-a-shape-none-of-them-produced.md).
- 🔴🔥**A QUERY THAT QUIETLY DROPS ROWS**: bare control param = property filter (OR needs `_`) → [bare-control-param](reference_a-bare-control-param-is-a-property-filter.md) · client filter over server-paged data → [paged-filter](reference_client-side-filter-over-server-paged-data.md) · scoping stopping at the JOIN = cross-tenant read → [join-scoping](reference_a-scoping-filter-that-stops-at-the-join.md) · unknown slug dropped by `.filter(Boolean)`.
- 🔴🔥**`_filters[field]` IS INERT**: OR reads a BARE field name; 41 sites never filtered → [inert-filters](reference_the-filters-query-param-is-inert-in-useobjectstore.md).
- 🔴🔥**THE OBVIOUS CAUSE WAS A DECOY: `cleanQuery()` HAS ZERO CALLERS** → [isnull-decoy](reference_the-isnull-filter-operator-is-dead-over-http.md). ✅or#3405. 🔑grep for CALLERS first; BOTH spellings returning 0 is the tell.
- 🔴🔥**ONE RESPONSE, LIVE ROWS AND AN HOUR-OLD `facets` BLOCK**: OR caches the facet 3600s and NO write invalidates it, so a folder pane offered a DELETED category and hid the live one → [stale-facet](reference_a-live-row-count-beside-an-hour-old-facet.md). 🔑add `_order` to bust the key; read the SCREENSHOT, the wrong folder times out like no folder.
- 🔴🔥**OPENREGISTER DROPS ANY PROPERTY THE SCHEMA DOES NOT DECLARE, SILENTLY** (200 + object back, field gone) → [undeclared-dropped](reference_openregister-drops-undeclared-properties-on-save.md). 🔑every review lost its author AND moderation status; a WBS task lost its phase. Diff the real register against the MOCK.
- 🔴🔥**A REMOTE PAYLOAD CARRYING `id`/`@self` OVERWRITES A LOCAL OBJECT**: `saveObject` resolves its target FROM the payload, PUT-semantically → [remote-id-overwrites](reference_a-remote-payload-with-an-id-addresses-a-local-object.md). 🔑an allowlist says "may this write", never "which object"; strip id/uuid/@self.
- ⚠️🔥🔥🔥 [`flow_runs.flow_id` is a UUID, NOT `flows.id`](reference_flow-runs-flowid-is-a-uuid-not-the-numeric-id.md) — the same wrong join gave a falsely-CLEAN pre-delete check (`0 runs` → I orphaned one) **and** a falsely-ALARMING sweep (1155 vs the true 493). 🔑 a type-mismatched join can neither pass nor fail. ⚠️ flow delete does **not** cascade runs/state.
- 🔴🔥**THE LINK LIVES ON THE CHILD**: dossiq `caseType` has NO `statusTypes`, 11 green tests over it → [child-link](reference_the-link-lives-on-the-child-not-the-parent.md) · a flow with NO `organisation` is returned by nothing, 🔑mapper vs endpoint count → [flow-no-org](reference_a-declared-flow-with-no-organisation-is-invisible.md).

## Access control and public endpoints

### Completed programmes — see [patterns](patterns.md)
- 🔴**A RUNNING SYNC IS INVISIBLE** · ⚠️**`docker exec` without `-i` DISCARDS a heredoc, exit 0** · 🔴**`#[PublicPage]` AND `@PublicPage` BOTH honoured.**
- 🔴**AN UNCONFIGURED CASCADE IS *OPEN*** → [empty-auth-block](reference_or-empty-authorization-block-is-open-omission-closes.md) · **a `read`-ONLY block IS the guard** → [omission](reference_declaring-read-only-authorization-denies-writes.md). **Measure widely, change narrowly.**
- 🔴**ANONYMOUS NAME DISCLOSURE** → [anon-name-lookup](reference_anonymous-name-lookup-bypasses-rbac.md) · **`#[PublicPage]` = "no NC SESSION"** → [not-anonymous](reference_publicpage-does-not-mean-anonymous.md) · **a gate that has only ever SKIPPED is unproven** → [stub-mirrors](reference_stub-must-mirror-the-real-class-method-surface.md).

- 🔴🔥**A SCHEMA RENAME DROPS ITS `authorization` BLOCK → REGISTER'S *PUBLIC* READ**: gifts and confidential items anonymous-readable, no error → [rename-widens-access](reference_a-schema-rename-can-silently-widen-access.md). 🔑the block is TOP-LEVEL, not under `x-openregister`.
- 🔴🔥**A PERMISSION FILTER THAT FAILS OPEN ON `[]`**: `OC.currentUser` is the uid STRING, so non-admins got an empty list and saw every admin-only entry → [gate-fails-open](reference_a-permission-filter-that-fails-open-on-an-empty-list.md).
- 🔴🔥**A PUBLIC OR SCHEMA LETS AN ANONYMOUS CALLER SET *EVERY* PROPERTY IT DECLARES** (status, handledBy, $refs); `readOnly` is a no-op on CREATE → [public-create-scoping](reference_openregister-cannot-scope-which-properties-a-public-create-may-set.md). 🔑whitelist in an APP ENDPOINT; portaliq's planned /api/traffic has the same shape.

## Manifest pages, widgets and nc-vue rendering

- 🔥🔥 [iframe render-gate race — blocked load beats async framable check](reference_iframe-render-gate-race-blocked-load-beats-async-check.md) — gate on `framableConfirmed`.
- 🔥🔥 hrmq r7 live-verify → 4 green-but-dead · [Manifest widgetKey=PHANTOM, renderer BYPASSES CnDetailPage](reference_manifest-widgetkey-phantom-and-renderer-bypass.md) — BUILD+EXECUTE a probe.
### 🔑🔥 nc-vue `NcActions` renders INLINE when there is exactly one valid action
`if (actions.length === 1 && validInlineActions.length === 1 && !forceMenu)
return renderInlineAction(...)`. `CnRowActions` only sets `force-menu` above
three actions — so a single-action row has **no three-dot trigger and no menu at
all**; the action renders as an `NcButton` carrying the forwarded testid.
⚠️ A helper that clicks then waits for a menu **navigates, then waits against the
page it already left**. Branch on the presence of `.action-item__menutoggle`.
🔑 The brief's premise ("the testid does not exist") was **wrong** — it exists
and the slugs were right.

### ⚠️🔥 Manifest column labels are SILENTLY RETRANSLATED by the app's own catalogue
`CnDataTable` paints `translateLabel(col.label)`, and pipelinq wires
`cnTranslate` to `t('pipelinq', key)`. **`l10n/en.json` maps `"Datum": "Date"`**
— so a Dutch source label in a manifest **is not what ships**. Resolve labels
through the shipped catalogue for the page's reported language rather than
loosening the assertion.

### 🔑 Proving seeding was NOT needed, from render order
`CnIndexPage` renders `CnDataTable` only in the `v-else-if` **after**
`effectiveObjects.length === 0` has claimed the empty state — **so a visible
table proves the collection had rows.** A structural proof beats re-seeding.

⚠️ Two live product bugs found: `CnDetailPage.widgetDisplayTitle()` returns
`content.title || undefined` for any `ownsTitle` registry entry, so three widgets
render the literal default **"Widget"**; and `client-commercial.content.include`
names three fields **the `client` schema does not declare**, so that widget
resolves zero fields.

- 🔴🔥**AN UNMATCHED VUE SLOT RENDERS NOTHING, SILENTLY — hermiq passed `#edge` to a canvas that had REMOVED it; 4 requirements green throughout on a stand-down naming tests that did not exist** → [unmatched-slot](reference_an-unmatched-slot-renders-nothing-silently.md). An exclusion reason naming no FILE cannot be checked.
- 🔴🔥**A CANVAS THAT APPLIES INSTEAD OF REPORTING** — keyboard edges drew and were never saved; the server blamed the NODE → [applies-not-reports](reference_a-component-that-applies-instead-of-reporting.md). jsdom renders ZERO Vue Flow nodes.
- 🔴🔥**PRESENT IS NOT WIRED**: exists ≠ runs → [class-vs-registration](reference_a-class-that-exists-is-not-a-class-that-runs.md) · icon falls back silently, 🔑count DISTINCT svg paths → [icon-fallback](reference_an-icon-component-that-falls-back-silently.md) · `postSchemaChange` skipped on fresh install yet marked EXECUTED, 🔑`changeSchema` → [postschema-skipped](reference_postschemachange-never-runs-on-a-fresh-install.md).
- 🔴**A HALF-DUTCH WIZARD**: CnSetupWizard translated the heading only → [wizard-i18n](reference_cnsetupwizard-translated-only-the-heading.md). ⚠️manifest is COMPILED into the bundle; `l10n/nl.js` is generated.
- 🔴🔥**A DASHBOARD WIDGET'S `type` RESOLVES AGAINST THE *LIBRARY* CATALOG** (`registerDashboardWidget`), NOT the app `registry` prop nor the page `slots` map; unknown type = "Widget not available" with NOTHING logged → [widget-type-catalog](reference_a-dashboard-widget-type-resolves-against-the-library-catalog.md). 🔑`CnStatWidget`'s `icon` has its OWN ~57-name catalog too (`AccountGroup`, not `AccountGroupOutline`).
- 🔴🔥**A NEW MANIFEST PAGE TYPE HAS THREE HOMES IN TWO REPOS**: nc-vue schema + component map, AND hydra-gates' canonical schema; gate-22 failed dossiq for CONFORMING → [page-type-three-places](reference_a-new-manifest-page-type-must-land-in-three-places.md). 🔑the app's green is not the fleet's green.
- 🔴🔥**A HALF-DUTCH SCREEN IS A COMPONENT BUG, NOT A MISSING KEY**: nc-vue translates SOME manifest fields; widget titles+countLabel never asked → [manifest-fields](reference_manifest-translation-is-per-field-not-per-manifest.md). 🔑check `.js` exists, then check nl.json, THEN write a key.
- 🔴🔥**A PAGE-TYPE COMPONENT READING `page.config` RENDERS EMPTY FOREVER**: CnPageRenderer SPREADS config as top-level props, passes no `page` → [spread-props](reference_a-page-type-component-must-read-the-spread-props-not-page-config.md). 🔑probe the empty-state marker to tell 'mounted empty' from 'never mounted'; a bare timeout with NO assertion = budget, not breakage.
- 🔴🔥**A `removals` WAIVER IS NOT PERMISSION TO DELETE THE PAGE**: only 5 of dossiq's 15 could go; `type:index` is replaceable, `type:custom` is NOT, and 3 waived to `Reports` whose cards ROUTE AT THEM → [removals-waiver](reference_a-removals-waiver-is-not-permission-to-delete-the-page.md). 🔑keep the `:id` detail routes.
- 🔴🔥**THE PAGE ACTIONS MENU ALWAYS CARRIES REFRESH** (`showRefresh` defaults true), so an app-declared Refresh is a 2nd one; 5 apps shipped both → [dup-refresh](reference_the-page-actions-menu-always-carries-refresh.md). 🔑the Vue button's handler is NOT bus-subscribed: deleting it leaves the DEAD one. gate-104. ⚠️e2e: `role=menuitem`.
- 🔴**A `_note` ON A MANIFEST *MENU* ENTRY FAILS GATE-22**: `_note` is a PAGE property; `menuItem` is `additionalProperties:false` → [note-menu-vs-page](reference_note-is-allowed-on-manifest-pages-but-not-menu-entries.md). 🔑the error names only `at /menu/4`; no node_modules ⇒ `degraded`, NOT a pass.
- 🔴**`flows`/`flow-detail` PAGE TYPES ARE DEPRECATED IN NC-VUE**: canonical is `index`+`entitySource:flows`+`rowRoute`, detail `flow`; ADR-077's workflow glyph is `SitemapOutline`, not `Sitemap` → [flows-deprecated](reference_the-flows-page-types-are-deprecated-in-nc-vue.md).
- 🔴🔥**A `removals` WAIVER IS NOT PERMISSION TO DELETE THE PAGE**: only 5 of dossiq's 15 could go; `type:custom` is NOT replaceable, and 3 waived to `Reports` whose cards ROUTE AT THEM → [removals-waiver](reference_a-removals-waiver-is-not-permission-to-delete-the-page.md). 🔑keep the `:id` detail routes.
- 🔴🔥**A PAGE-TYPE COMPONENT READING `page.config` RENDERS EMPTY FOREVER**: CnPageRenderer SPREADS config as top-level props → [spread-props](reference_a-page-type-component-must-read-the-spread-props-not-page-config.md). 🔑probe the empty-state marker to tell "mounted empty" from "never mounted".
- 🔴**A CARD-IN-CARD HOVER IS AN INSET, NOT A DIFFERENT COMPONENT** → [hover-inset](reference_a-card-in-card-hover-is-an-inset-not-a-different-component.md). 🔑diff `getBoundingClientRect()` vs the wrapper; never sample `[0]`; one page load per state.
- 🔴**A STARTER REPORT IS A MANIFEST CHANGE, NOT CODE**: type:dashboard stat/chart/table read OR directly → [declarative-reports](reference_declarative-report-widgets-over-openregister.md). 🔑chart says `sumField`, stat says `field`; filters are scalar-equality ONLY and fold neither case nor language.
- 🔴🔥**A SLOT OVERRIDE SILENTLY DROPS THE PROPS THE DEFAULT BINDING PASSED**: `#menu` lost `isAdmin`, so Admin settings rendered for NOBODY → [slot-drops-props](reference_a-slot-override-silently-drops-the-props-the-default-binding-passes.md). 🔑fixing it uncovered a 2nd defect IN ITS OWN TEST.
- 🔴**`referenceType` MUST BE THE INTEGRATION ID**, and its validator has ZERO callers so a wrong value is inert until wired → [referencetype-id](reference_referencetype-must-be-the-integration-id.md). 🔑write a LITERAL: gate-24 regexes the source, so `self::LEAF_ID` reads as EMPTY.
- 🔴🔥**`menu[].query` PRESETS DO NOT RESOLVE `@` TOKENS**: only the PAGE filter does, so `?userId=@me` filters on the literal string → [query-no-tokens](reference_menu-query-presets-do-not-resolve-at-tokens.md). 🔑ADR-097 D5's remedy is inert for 9 of humaniq's 13 duplicate index pages.
- 🔴🔥**THE LIBRARY'S SCHEMA ACCEPTED TWO MANIFEST KEYS ITS BUNDLE NEVER READ**: `headerActions[]` + nav child `order` validated green, rendered nothing → [headeractions-unread](reference_manifest-index-headeractions-and-form-dialog-slot.md).
- 🔴🔥**A REGISTRY NORMALISER DROPS ANY DESCRIPTOR KEY NOT IN ITS LIST** → [registry-normaliser](reference_a-registry-normaliser-drops-any-key-not-in-its-list.md). 🔑**openregister's bundle owns the registry**, so a leaf fix needs OR rebuilt.
- 🔴🔥**A WIDGET READING ITS OWN COLLECTION MUST NOT INHERIT A SHARED `emptyState`**: recordings existed, page said "no traffic" → [own-source-empty](reference_a-widget-with-its-own-source-must-not-inherit-a-shared-empty-state.md).
- 🔴🔥**`fetchCollection('<slug>')` ISSUES *NO REQUEST* if the slug is absent from `src/config/objectTypes.js`** → [objecttype-unregistered](reference_a-component-read-through-the-object-store-needs-its-type-registered.md). 🔑an ABSENT request ≠ an empty 200.
### A form that renders before its fetch lands discards what you type (2026-09-06)

→ [a-form-that-renders-before-its-fetch-lands-discards-what-you-type](reference_a-form-that-renders-before-its-fetch-lands-discards-what-you-type.md)

A modal that self-fetches its object and then calls `resetForm()` (which REPLACES the
form model) destroys anything typed during the round trip, silently, and shows an
existing object's fields as empty meanwhile. 🔑 It presents as a **broken save path**;
repeat the clicks after a 5s pause and it stores correctly. Fix by not rendering the
fields until the object is there, not by guarding resetForm.

- 🔴**A FORM RENDERING BEFORE ITS FETCH LANDS DISCARDS YOUR INPUT**; presents as a broken SAVE path → [form-resets](reference_a-form-that-renders-before-its-fetch-lands-discards-what-you-type.md). 🔑retry after 5s.
- 🔴🔥**A PAGE TEMPLATE DROPS A PARAM IT DOES NOT DECLARE**: the placeholder AND the `params` entry are both needed → [template-drops-param](reference_a-page-template-drops-a-param-it-does-not-declare.md). 🔑a manifest edit whose PARITY CHECK STILL PASSES did nothing.
- 🔴🔥**A CROSS-APP LEAF'S JS HALF IS NEVER LOADED**: gate-24 green, renders NOTHING → [leaf-js-never-loaded](reference_a-cross-app-leafs-js-half-was-never-loaded.md). 🔑`requiredApp` on a widget WORKS.
- 🔴🔥**A `type:"custom"` WIDGET INSIDE A TAB RENDERS NOTHING AND LOGS NOTHING** (the page slot is for GRID items; tabs resolve by registry TYPE), and `check:manifest` still passes → [custom-in-tab](reference_a-custom-widget-inside-a-tab-renders-nothing.md).
- 🔴🔥**ZERO RESULTS AND ZERO FAILURES IS NOT "NOTHING"**: calendar, nc-widget and mail widgets all said "no items" when the truth was unconfigured or unservable → [empty-means-unconfigured](reference_an-empty-state-that-means-not-configured.md). 🔑they differ in SHAPE, not count.
- 🔴🔥**A CROSS-APP LEAF IS DARK WITHOUT A `leaves` WEBPACK ENTRY**, and the parity gate compares the two halves without asking whether either is on a page → [leaves-entry](reference_a-cross-app-leaf-needs-a-leaves-webpack-entry.md). 🔑THREE conventions exist: a 404 on `<app>-leaves.js` is NOT dark (hermiq+decidiq load their own way). Check the NETWORK LOG.
- 🔴🔥**A COMPONENT INJECTED THE CONTEXT FOR ONE CHECK AND PASSED THE NULL PROP FOR ANOTHER**, so the AI panel ran contextless and, failing OPEN, offered every agent and picked the wrong one → [inject-vs-prop](reference_a-component-that-injects-a-context-for-one-check-and-passes-the-prop-for-another.md). 🔑if a component reads one state two ways, one way is the bug.
- 🔴**nc-vue `CnStatWidget` `@range.*` tokens never resolved until 2.57.2** (FIXED 09-28, nextcloud-vue#1273/#1274); `@object.*` in a card route and the blank per-tile picker FIXED in 2.57.3 (#1275/#1276) → [range-tokens](reference_cnstatwidget-range-tokens-never-resolve.md).
- 🔴**A CUSTOM PAGE NAMING A COMPONENT THE REGISTRY LACKS RENDERS 'This page is empty' WITH NO ERROR**: 14 learniq pages (attendance marking, gradebook, exports) dark at 76a4a05 → [unregistered-page-component](reference_a-custom-page-naming-an-unregistered-component-renders-as-an-empty-buildiq-page.md). 🔑diff manifest `component` strings against `registry.js`. (moved from MEMORY.md 2026-09-27)

## Nextcloud framework and app wiring

- ⚠️🔥🔥🔥 [one `extends` on another app's class 500s EVERY route when that app is absent](reference_lazy-di-cannot-make-extends-lazy.md) — the router reflects every controller. 🔑 only the class HEADER is fatal.
- 🔴🔥**RENAMING A BACKGROUND-JOB CLASS ORPHANS ITS `oc_jobs` ROW** — `<job>` REGISTERS, never de-registers; the dead row fails to build every cron tick and only LOGS → [job-rename-orphan](reference_a-job-class-rename-orphans-its-oc-jobs-row.md). Needs a repair step.
- 🔴🔥**A DELETED OPENREGISTER CLASS FATALS EVERY WRITE IN EVERY APP**: a global listener constructor-injected it → [or-class-deleted](reference_a-deleted-openregister-class-fatals-every-write-in-every-app.md). 🔑resolve OR collaborators LAZILY behind `class_exists`.
- 🔴🔥**PROBE THE SPA CATCH-ALL, DO NOT GREP `routes.php`**: `Routes::standard()` installs it invisibly → [spa-catchall](reference_probe-the-spa-catch-all-do-not-grep-routes-php.md). 🔑a route BELOW the catch-all returns the Vue shell with 200; the RELOAD of a deep link is the test.
- 🔴🔥**A `/{path}` CATCH-ALL REGISTERS BEFORE `resources` HOWEVER LAST IT SITS**: ate 17 ZGW routes, HTTP 200 + HTML, nothing logged → [catchall-before-resources](reference_a-spa-catch-all-registers-before-resources-however-last-it-looks.md). 🔑`(?!api/).+`.
- 🔴🔥**TWO ROUTES WITH THE SAME CONTROLLER+ACTION ARE ONE ROUTE**: NC names them `app.controller.action` and `add()` OVERWRITES; opencatalogi lost 27 of 175, fleet-wide 40+ → [route-name-collision](reference_two-routes-with-the-same-controller-action-are-one-route.md). 🔑URL and VERB are not in the name; use `postfix`.

## Silent failures in app code

- 🔴🔥**A CATCH THAT RETURNS THE LEGITIMATE "NOTHING FOUND" VALUE CANNOT BE OBSERVED** — every OR quota read 0 on NC34 → [catch-hides-bug](reference_a-catch-that-returns-the-legitimate-value-hides-the-bug.md).
- 🔴🔥**`isset($this->logger)` ON A PROPERTY NOTHING INJECTS IS ALWAYS FALSE** — and the dead line was the one that would have solved the bug → [unset-guard](reference_a-guard-that-cannot-be-set-is-always-off.md).
- 🔴🔥**A MIGRATION WITHOUT `runAsSystem()` MIGRATES NOTHING** — 14 decidiq templates failed; upgrade said "successful" → [no-identity](reference_a-repair-step-without-an-identity-migrates-nothing.md). A step that SKIPS looks exactly like one that SUCCEEDED.
- 🔴🔥**AN ERROR HANDLER THAT THROWS HIDES ITS OWN ERROR**: a null opis error 500'd the 400 → [handler-throws](reference_an-error-handler-that-throws-hides-the-error-it-was-formatting.md). 🔑the e2e ARTIFACT log had file+line.
- 🔴🔥**A REPAIR STEP'S `catch(\Throwable)` HID A SLUG THAT DOES NOT EXIST**: RBAC backfill never ran, 0→22 bodies → [repair-catch-slug](reference_a-repair-steps-catch-hides-a-slug-that-does-not-exist.md). 🔑assert setSchema literals vs declared slugs.
- 🔴🔥**A RECOMPUTE THAT CANNOT SEE ITS SOURCE OVERWRITES THE STORED VALUE**: `2026-0013` → `2026-`, every case edit 400'd → [recompute-overwrites](reference_a-recompute-that-drops-its-source-overwrites-the-stored-value.md).
- 🔴🔥**A PARKED NODE LOST ITS TASK UUID AND MADE A DUPLICATE**: the slot was dropped whenever the PASS ended non-suspended (≠ terminal); every heartbeat re-suspended forever → [pass-not-terminal](reference_a-pass-ending-not-suspended-is-not-terminal.md).
- 🔴🔥**A SIBLING NODE PUTS THE FORM ANSWERS ON THE BAG AND THIS ONE DOES NOT**: user-task form values are validated, stored, then DISCARDED; `PortalTaskNode:450` has the missing line → [answers-discarded](reference_a-sibling-node-puts-the-answers-on-the-bag-and-this-one-does-not.md). 🔑stored ≠ reachable.
- 🔴🔥**A NULLABLE FLAG SET ONLY INSIDE A LOOP IS `null` WHEN THE LOOP NEVER RUNS** → [three-meanings](reference_one-nullable-flag-carrying-three-meanings-spins-forever.md). 🔑test `asked===0` BEFORE `answered===0`.
- 🔴🔥**A `catch(Throwable)` THAT ONLY LOGS + A SCHEMA NEVER ATTACHED = EVERY DIGITAL POST RECORD DROPPED ON SEND**, letter out, evidence gone → [logged-catch-evidence-loss](reference_a-logged-catch-around-a-store-write-turns-a-missing-schema-into-silent-evidence-loss.md). 🔑declaring is not attaching; fix the BINDING, not the count.

## Notes kept from the moved index blocks

These kept their own files; only the index line moved here, because MEMORY.md was
approaching the 24.4KB read limit at which its tail is silently dropped.

Verbatim index lines; detail lives in each linked file.

Verbatim; the index kept a 📦 pointer.

The index hit its size budget. These entries are verbatim what it used to say; the linked reference file is always the fuller account.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (155)

- [[a-37-character-slug-cannot-be-referenced]]: OpenRegister types a relation column as varchar(36), so a seed object referenced BY SLUG is silently dropped when that slug is 37+ characters.
- [[a-bare-control-param-is-a-property-filter]]: OpenRegister applies an UNRECOGNISED query parameter as a property filter, so `?limit=200` returns an empty result set with HTTP 200 — 47 learniq queries were silently returning nothing
- [[a-card-in-card-hover-is-an-inset-not-a-different-component]]: Two apps whose KPI tiles hover differently were the same component; the difference was padding, and measuring the inset from the wrapper is what found it
- [[a-catch-that-returns-the-legitimate-value-hides-the-bug]]: openregister's quota read 0 for every user on NC34 because the catch returned 0 — the same value the method legitimately returns
- [[a-class-that-exists-is-not-a-class-that-runs]]: ImportFlowRegister was fully written and named ZERO times in info.xml, so the flows register never appeared — and the ADR that exists to prevent this checks only the half that complied.
- [[a-company-provisioned-with-the-persons-email-gets-the-persons-vcard]]: pipelinq contactsUid is never minted locally, so creating a client or contact from a flow needs ContactVcardService; and its matcher searches email first, so passing the person's email when provisioning the company returns the person's vCard
- [[a-component-read-through-the-object-store-needs-its-type-registered]]: pipelinq's DeliverabilitySettings asked the object store for mailTransport and no HTTP request was ever issued, because the slug was missing from src/config/objectTypes.js
- [[a-component-that-applies-instead-of-reporting]]: CnGraphCanvas reports changes to the host; one keyboard path called addEdges() instead, so the edge drew on screen and was never saved
- [[a-component-that-injects-a-context-for-one-check-and-passes-the-prop-for-another]]: CnAiCompanion injected cnAiContext for isChatPage but handed the child panel the raw context prop, which CnAppRoot never sets, so inside every app shell the panel ran with no page context and silently offered the wrong AI agent.
- [[a-cross-app-leaf-needs-a-leaves-webpack-entry]]: An OpenRegister leaf renders nowhere unless its app builds a `leaves` webpack entry, and the parity gate cannot see that neither half is on the page
- [[a-cross-app-leafs-js-half-was-never-loaded]]: ADR-066 leaves registered server-side, passed gate-24 on BOTH halves, and rendered NOTHING on a consuming app's page: no code path ever enqueued the providing app's bundle. humaniq-hours was dark on dossiq for its whole life.
- [[a-custom-page-naming-an-unregistered-component-renders-as-an-empty-buildiq-page]]: learniq 2026-09-25: 14 manifest custom pages name a nextcloud-vue component (CnDataMatrix, CnWizardDialog, CnExportWizard...) that src/registry.js never registers; the page renders 'This page is empty, open the Buildiq editor' with zero console errors. Attendance marking, gradebook, bulk enrol, QTI import, audit-pack export are dark.
- [[a-custom-widget-inside-a-tab-renders-nothing]]: `CnDetailPage` renders a `widget-<id>` slot only for LAYOUT grid items, so a `type:"custom"` widget named as a tab child renders nothing, logs nothing and still passes check:manifest
- [[a-dashboard-widget-type-resolves-against-the-library-catalog]]: A manifest dashboard widget's TYPE resolves against the LIBRARY's widget catalog (registerDashboardWidget), not the app's `registry` prop and not the page's `slots` map — an unregistered type renders 'Widget not available' with nothing logged.
- [[a-declared-flow-with-no-organisation-is-invisible]]: An x-openregister-flows declaration imports with organisation NULL, and every flow read is organisation-scoped — so the flow exists in the table and is returned by nothing, and can never be adopted
- [[a-deleted-openregister-class-fatals-every-write-in-every-app]]: OpenRegister #3302 deleted ApprovalChainMapper; buildiq constructor-injected it into a listener registered globally on ObjectCreatedEvent, so EVERY object write in EVERY app 403'd. CI was green for hours.
- [[a-detail-page-widget-only-receives-the-props-the-component-declares]]: CnDetailWidgetHost hands a widget only the content keys the component declares as props (pickDeclaredProps), so a dashboard-only alias like chartKind silently renders the default chart on a detail page.
- [[a-disabled-projection-hides-its-own-defects]]: A projection that arrives DISABLED cannot be observed, so its defects are invisible by construction — dossiq's flow projection emitted UUIDs into a name-resolving node for months
- [[a-form-that-renders-before-its-fetch-lands-discards-what-you-type]]: A modal that self-fetches its object and calls resetForm() when the fetch resolves silently throws away anything typed first; it reads as a broken save path, not a render-order bug.
- [[a-fragment-keyed-on-the-title-overlays-nothing]]: A register.d fragment naming a schema the monolith does not declare creates one instead of failing, so the overlay applies perfectly to nothing
- [[a-guard-that-cannot-be-set-is-always-off]]: RegisterMapper's four logging branches were guarded by isset($this->logger) on a property never injected, so all were permanently dead; plus my own two self-inflicted versions of the same shape
- [[a-job-class-rename-orphans-its-oc-jobs-row]]: Renaming a background-job class leaves a dead oc_jobs row that Nextcloud never removes; the job silently stops on every existing instance.
- [[a-live-row-count-beside-an-hour-old-facet]]: A live row count beside an hour-old facet
- [[a-logged-catch-around-a-store-write-turns-a-missing-schema-into-silent-evidence-loss]]: integriq posted digital post and dropped every record of it, because the schema was never attached to the register and the write sat in a catch(Throwable) that only logs.
- [[a-manifest-page-can-look-complete-and-draw-empty-because-of-a-config-contract-detail]]: Two dossiq pages drew empty or lost text because config values did not match the contract: a period preset id sent as the API's `period` param, and record-list rows reading their second line from `meta` while the widget declared `text` (feed layout only).
- [[a-menu-group-moved-by-menu-layout-loses-its-visibleif]]: Relocating a menu group via learniq's menu-layout.json drops the group's visibleIf, and nc-vue 2.57 CnReportsPage ignores a card's visibleIf, so segment gates silently never run
- [[a-mock-register-import-duplicates-every-schema-slug]]: Importing dossiq_mock_register.json beside the real one gives every slug TWO schemas; OpenRegister rewrites a `$ref` slug to a numeric id and can pick the mock, so a reference picker silently offers placeholder rows
- [[a-new-manifest-page-type-must-land-in-three-places]]: A new app-manifest page type needs the nc-vue schema, the nc-vue component map AND hydra-gates' own canonical schema; fixing one leaves gate-22 failing apps for conforming to the standard.
- [[a-new-schema-property-is-not-live-until-an-upgrade]]: Adding a property to a register JSON changes nothing on a running instance; the import runs in a repair step at `occ upgrade`, so a filter on that property silently returns zero rows
- [[a-package-install-adopts-an-existing-case-type-without-its-fields]]: In dossiq, installing a package whose case type already exists only adopts it, so the package's own case-type fields never reach instances that had it; since decision 273 adoption fills missing fields only
- [[a-page-template-drops-a-param-it-does-not-declare]]: A pageInstance param that the pageTemplate does not declare in BOTH its page body and its params list is discarded during expansion, with no error anywhere.
- [[a-page-type-component-must-read-the-spread-props-not-page-config]]: CnPageRenderer spreads a manifest page's config keys as top-level props and never passes a `page` object, so a page-type component reading page.config renders empty for every consumer
- [[a-pass-ending-not-suspended-is-not-terminal]]: OR flow runs wedged forever because persistResult dropped parked nodes' resume slots whenever a pass ended non-suspended, so the node lost its task uuid and created a duplicate task
- [[a-permission-filter-that-fails-open-on-an-empty-list]]: CnAppNav shows every item when the permissions prop is empty, and dossiq passed [] for non-admins, so an ordinary account saw every admin-only menu entry.
- [[a-read-rule-comparing-a-user-id-to-a-profile-uuid-never-matches]]: learniq records stored learnerId as a LearnerProfile uuid while read rules and field notifications compared it to the signed-in user id, so pupils could not read their own records; Ruben kept the uuid and added learnerUserId
- [[a-recompute-that-drops-its-source-overwrites-the-stored-value]]: A recompute that cannot see its source overwrites the stored value
- [[a-register-or-seed-change-without-an-app-bump-never-reaches-existing-installs]]: A register version bump (RBAC rules, schemas) without an app version bump never re-imports on any existing install, and shipped seed objects and packages were skipped on upgrade too; gate-120 (.github #851) now refuses a register bump without an app bump
- [[a-registry-normaliser-drops-any-key-not-in-its-list]]: nc-vue's integration registry.register() copies a FIXED key list; a new descriptor key vanishes at registration while source, build and bundle all still show it
- [[a-remote-payload-with-an-id-addresses-a-local-object]]: OpenRegister resolves the object it writes FROM the payload, so passing a remote object array to saveObject turns \"install\" into \"overwrite\" — a schema allowlist does not cover it
- [[a-removals-waiver-is-not-permission-to-delete-the-page]]: menu-layout removals hide an entry and keep the page; a removalsReplacedBy target proves where the user lands, never what they can do there, and type:index vs type:custom decides which
- [[a-renamed-app-id-silently-hid-the-buildiq-button]]: The orange Buildiq edit button vanished from all 21 fleet apps because nextcloud-vue looked up OC.appswebroots['openbuild'] after the app id shipped as buildiq, with no error anywhere.
- [[a-repair-step-without-an-identity-migrates-nothing]]: A migration runs during occ upgrade where there is NO session, so OpenRegister sees 'Anonymous' and refuses every create — and $output->warning() does not fail the upgrade, so it still says "Update successful
- [[a-repair-steps-catch-hides-a-slug-that-does-not-exist]]: A setSchema() slug typo threw on every upgrade, and the repair step's mandatory catch(\\Throwable) turned it into a warning, so an entire RBAC backfill never ran.
- [[a-running-sync-is-invisible]]: A synchronization run is a single blocking HTTP POST with NO progress record — synchronization.status is null on every sync and 0 execution_traces are 'running' mid-run; the flow-run machinery already has what is missing
- [[a-saved-view-carried-only-filters-so-turning-list-pages-into-views-dropped-their-page-features]]: In Oct 2026 an nc-vue saved view could carry only filters and a sort, so converting dossiq list pages (team queue, Aan mij toegewezen, AVG-verzoeken) into views on Zaken silently dropped counts, chips, side cards, columns, tabs and urgency order; inventory the page first and keep it a page until the view can carry everything.
- [[a-schema-rename-can-silently-widen-access]]: Renaming an OpenRegister schema drops its authorization block unless you copy it, and the fallback is the register baseline's PUBLIC read — no error, nothing visibly different.
- [[a-schema-slug-resolved-instance-wide-lands-on-another-apps-schema]]: OpenRegister schema slugs are NOT unique instance-wide; an unscoped SchemaMapper::find(slug) picked another app's `task` schema, so dossiq wrote tasks and merged its calculations into a foreign register, silently.
- [[a-scoping-filter-that-stops-at-the-join]]: OpenRegister's aggregation narrowed the PARENT rows to one tenant and computed the JOIN over every tenant — the page showed another administration's budget as this one's, with no error and a completely plausible number.
- [[a-sibling-node-puts-the-answers-on-the-bag-and-this-one-does-not]]: A flow task form's answers are validated and stored, then discarded, because only the portal node copies them onto the outcome bag.
- [[a-slot-override-silently-drops-the-props-the-default-binding-passes]]: Overriding CnAppRoot's #menu slot dropped isAdmin, so openregister's Admin settings entry rendered for nobody.
- [[a-spa-catch-all-registers-before-resources-however-last-it-looks]]: A /{path} SPA catch-all placed LAST in routes.php still shadows every api/ resource route, answering JSON callers the SPA shell with HTTP 200
- [[a-tool-has-two-names-and-the-ui-shows-the-wrong-one]]: MCP tools carry a dotted mcpId AND an underscored name alias; hermiq's agent editor shows the underscored form while ToolGrantResolver matched only the dotted one, so a grant copied from the UI resolved to zero tools — silently
- [[a-transition-listener-behind-a-default-off-flag-is-dark]]: OpenRegister transition events carry numeric register/schema ids unless transition_event_slug_contract=yes (default no), so learniq listeners comparing slugs exited silently; Ruben chose to make listeners match slug or id
- [[a-union-type-silently-drops-the-whole-schema]]: A JSON-Schema union type (\"type\": [\"string\",\"null\"]) makes OpenRegister's importer drop the ENTIRE schema, with no error and nothing at warn level.
- [[a-value-allowlist-silently-swallows-the-new-member]]: Adding an enum member to a schema is not enough when a listener stamps that property through its own hardcoded allowlist
- [[a-widget-with-its-own-source-must-not-inherit-a-shared-empty-state]]: A dashboard widget reading its own collection renders empty forever if it inherits an emptyState computed from the shared daily rollup
- [[an-empty-state-that-means-not-configured]]: Three widgets said 'no items / no events' when the truth was 'nothing is configured' or 'this cannot be shown here' — zero results AND zero failures is the signature
- [[an-error-handler-that-throws-hides-the-error-it-was-formatting]]: an-error-handler-that-throws-hides-the-error-it-was-formatting
- [[an-example-set-install-that-is-refused-writes-nothing-and-six-ways-content-fails-to-arrive]]: One refused value rejects the whole example set, and content that is accepted can still fail to arrive or be kept for six traced reasons.
- [[an-icon-component-that-falls-back-silently]]: CnIcon answers an unknown name with a help-circle and no warning — so a wrong icon name renders as a question mark, and the tell is that SEVERAL entries draw the SAME glyph
- [[an-unmatched-slot-renders-nothing-silently]]: hermiq passed #edge to a canvas that had removed that slot; ~120 lines compiled, reviewed clean and rendered nothing, with four requirements green throughout
- [[an-unreadable-amount-must-never-become-zero]]: Five fleet defects on 19 Sep 2026 cast an unparseable money amount to 0.00 or summed floats; hold money in integer cents and return indeterminate, never zero
- [[anonymous-name-lookup-bypasses-rbac]]: openregister's GET /api/names/{id} is #[PublicPage] and resolves any object's name with _rbac:false and _multitenancy:false — anonymous cross-tenant disclosure in the foundation repo
- [[apphost-settingsservice-di-collision]]: AppHost Bootstrap aliases the leaf app's \\Service\\SettingsService FQCN to AppHostSettingsService → TypeError 500 on /api/settings if the leaf re-registers only its controller, not its service
- [[appstore-catalog-30mb-and-appconfig-blob-trap]]: NC App Store apps.json is ~30MB and ignores ?filter — caching it whole into oc_appconfig poisons EVERY request the app makes
- [[bare-schema-key-refs-survive-a-slug-rename]]: OpenRegister relations refer to their target by BARE schema key as well as by #/components/schemas path — a rename tool that only rewrites the path form leaves dangling refs that nothing reports
- [[broker-verdict-differs-inside-a-flow-run]]: RESOLVED: the broker denying inside a FlowRunService run was an UNRENDERED {{placeholder}} sent as a credential id — three layers of swallowed/opaque errors each made it vaguer, ending in a misleading ENOENT
- [[client-side-filter-over-server-paged-data]]: Filtering client-side over a server-PAGED collection silently drops rows — planix lost projects, miscounted tasks, and orphaned data on delete
- [[cnformdialog-field-order-and-help-text-rules]]: nc-vue CnFormDialog (fieldsFromSchema) orders fields by a numeric `order`, else alphabetically; a description over 120 chars becomes an (i) popover cut to its first sentence; x-help forces the (i); inline create needs x-allow-create and the register passed in
- [[cnsetupwizard-translated-only-the-heading]]: CnSetupWizard routed only stepTitle through cnTranslate; step.body, the tab-strip labels and choice option labels rendered raw, so an app's correct Dutch could never appear.
- [[cnstatwidget-range-tokens-never-resolve]]: nc-vue CnStatWidget @range tokens, @object tokens in a tile route, and the blank per-tile picker: all fixed (2.57.2, 2.57.3); history of the portaliq workaround
- [[consultations-multiselect-and-reactions-table]]: Consultations multi-select type dropdown (nc-vue CnIndexPage/CnQuickFilterBar) + reactions table moved to detail main body + dropped count fields
- [[convention-fqcn-discovery-must-read-info-xml-namespace]]: Cross-app discovery that guesses a namespace as ucfirst(appId) silently drops every app whose namespace is not one lowercase word; class_exists false is not an error.
- [[credential-broker-ui-deploy-and-openbuild-register-wiring]]: How the doriath/OR credential-broker CnCredentials UI is deployed + wired, and openbuild virtual-app register/version gotchas learned live on :8080
- [[dashboard-grid-floats-by-default-so-size-to-content-leaves-empty-bands]]: nc-vue dashboards float by default (gridFloat true), so a card set to sizeToContent keeps its row and leaves an empty band; set gridFloat false so cards close up.
- [[declarative-report-widgets-over-openregister]]: A starter report is a manifest change, not code — type:dashboard stat/chart/object-table widgets read OpenRegister directly; four contract details bite.
- [[declaring-read-only-authorization-denies-writes]]: OMISSION IS THE MECHANISM — an OpenRegister authorization block that lists only `read` deliberately fails closed on writes; completing the block reopens a vulnerability, and I opened 5 PRs doing exactly that before a test stopped me
- [[demo-fixture-dates-must-be-offsets-not-dates]]: A demo dataset with absolute dates is right the day it is written and wrong every day after; and a materialised deadline cannot be written, only caused by backdating its source field.
- [[dossiq-example-rows-must-match-their-schema-types-and-install-only-with-the-opt-in]]: Example and seed rows are validated against the register schema, so uuid-format references need the @ref:<schema>:<slug> token, JSON-string properties must be encoded strings, and package examples install only when demo_data_decided is installed.
- [[dossiq-organisations-and-pipelinq-tickets-have-no-join-key]]: A pipelinq ticket points at a pipelinq client, nothing links it to a dossiq kvkCompany (masterEntityRef empty, no kvkNumber on client), so an 'Open tickets' column on dossiq organisations would read 0 or guess by name.
- [[event-message-subscription-uuid-into-integer-100pct-dead]]: openconnector event delivery was 100% dead — createEventMessage wrote a UUID into the INTEGER subscriptionId (same bug as eventId, half-fixed); empty event_message table was the tell
- [[every-app-entry-point-must-import-the-library-css-and-translations]]: An app entry file (main or admin settings) that does not import @conduction/nextcloud-vue's stylesheet or register its translations renders unstyled or English, and can look fine only because another app's copy of the library CSS happens to be on the page.
- [[example-set-check-validates-the-mounted-app-so-a-branch-cannot-be-checked]]: `example-set:install --check` loads each app's set from the installed (mounted) folder and the live schemas, so it cannot test a branch and cannot see schema fields the instance has not re-imported.
- [[example-set-links-written-straight-into-or-skip-the-apps-side-effects]]: Example-set objects are written directly into OpenRegister, so app logic that only runs through the app's own API (dossiq moving a linked document's file into the case folder) never runs; the data exists but the screen is empty.
- [[facet-composition-multiplies-page-queries]]: Composing facets onto a detail page turns one page load into one object-list query PER WIDGET — 16-18 each on decidesk's hubs; it surfaces as e2e timeouts, not as a failing test
- [[flow-runs-flowid-is-a-uuid-not-the-numeric-id]]: oc_openregister_flow_runs.flow_id and flow_state.flow_id hold the flow UUID, not flows.id — joining on the numeric id silently matches NOTHING, and deleting a flow does not cascade its runs
- [[four-layers-agreed-on-a-shape-none-of-them-produced]]: shillinq's budget-line page rendered \"No budget lines\" over live data because the declaration, the placeholder, the normaliser and the drilldown filter were each written against an imagined API — every one failing silently with HTTP 200.
- [[grep-a-public-path-pr-for-rbac-false-writes-before-merging]]: Before merging any PR that touches a PublicPage/webhook path, grep its diff for saveObject/createObject with _rbac false; Ruben rejected that bypass (ADR-099)
- [[iframe-render-gate-race-blocked-load-beats-async-check]]: Rendering an iframe before an async server framable-check resolves lets the browser's blocked-frame load event mask the fallback; sync mocks hide it
- [[integriq-adhoc-calls-must-not-persist-their-log]]: integriq call_log.source must be a uuid, so ad-hoc calls (JWKS fetch, LTI) need persistLog false or the call fails; and sessionless EventService lookups hid subscriptions behind multitenancy
- [[integriq-scrubbed-the-basic-auth-username-out-of-response-bodies]]: integriq's CallService treated a basic-auth USERNAME as a secret and redacted it from response bodies, so with desk user 'stackiq' the field stackiqId reached the flow as ***REDACTED***Id (fixed 2026-10-01, integriq#2428)
- [[lazy-di-cannot-make-extends-lazy]]: A controller EXTENDING a class from another app 500s EVERY route when that app is absent — NC's router reflects every controller, and no amount of lazy DI makes inheritance lazy
- [[learniq-example-sets-are-generated-by-python-scripts]]: learniq example-set JSON is generated from scripts/example-sets/<set>.py; edit the Python, append new schemas and objects at the end so no uuid moves, and validate with --check
- [[learniq-naming-false-friends]]: In learniq CurriculumPlan is a grading plan, LearningPlan/GroupPlan goals are free-text care goals unrelated to Competency (SLO kerndoelen), and there is no Subject schema (Competency.subjectId points at Course)
- [[manifest-index-headeractions-and-form-dialog-slot]]: nc-vue index vs dashboard headerActions use DIFFERENT contracts; the built-in index Add CTA opens the GENERIC schema form — override it via the form-dialog slot
- [[manifest-translation-is-per-field-not-per-manifest]]: nc-vue components translate SOME manifest fields and not others. A half-Dutch screen is not a missing key; it is a field whose component never called cnTranslate. Check the component before adding translations.
- [[manifest-widgetkey-phantom-and-renderer-bypass]]: A v2 manifest key can be SCHEMA-LEGAL but read by nothing — CnPageRenderer's body-widget branch bypasses CnDetailPage entirely, and unresolvable widgetKeys render silently. Six live-dead instances in hrmq; gate with check:widget-keys.
- [[mapped-syncs-never-skip-and-updates-mint-contracts]]: Two openconnector legacy-engine defects, both FIXED 2026-08-20: a mapped sync could never skip (DateTime compared to an ATOM string), and every rerun minted a fresh contract identity upstream of every writer. D2 took FOUR attempts — the first three fixed the wrong layer.
- [[menu-query-presets-do-not-resolve-at-tokens]]: ADR-097 D5 says collapse duplicate index pages into menu[].query presets, but query values skip token resolution, so an @me preset silently filters on the literal string.
- [[method-exists-and-is-callable-both-lie-on-call]]: 2026-08-12 — method_exists() is false for __call() methods (incl. Entity::getId), and the standard is_callable() fix returns TRUE for every name, turning a silently-off guard into a silently-on one
- [[method-exists-is-false-for-nc-entity-magic-setters]]: method_exists() is FALSE for NC Entity @method/__call setters, so a method_exists-guarded copy loop silently sets NOTHING — launchpad version restore never restored anything (2026-08-04).
- [[named-args-to-magic-setters-are-no-ops]]: A named argument to a PHP magic setter silently sets nothing — openregister's object locking was a no-op that logged success
- [[nc-app-group-restriction-publicpage]]: How Nextcloud app-group restriction interacts with @PublicPage vs @NoAdminRequired routes (verified live)
- [[nc-security-defaults]]: Nextcloud SecurityMiddleware default behavior — controllers without @NoAdminRequired ARE admin-only. Common wave-3 agent false-positive.
- [[nc-vue-widget-options-that-reach-nothing]]: Several nc-vue widgets silently ignored a config option because they copy a fixed key list, read only injected context, or only reload on one trigger; the manifest was valid and the page rendered.
- [[nc34-icon-contrast-header-and-appstore]]: NC34 white-on-white icon gotchas — header contrast is driven by --color-background-plain-text + --background-image-invert-if-bright (a light header theme MUST set both); the appstore app-management list inlines raw app.svg and white path-level fills vanish
- [[new-tenant-filter-needs-an-index-and-a-reaper]]: Adding an organisation filter to a big append-only table cost 48,048 rows scanned per request; and a status nothing read (`running`) hid 68 permanently-stuck rows
- [[note-is-allowed-on-manifest-pages-but-not-menu-entries]]: A `_note` on a manifest MENU entry fails gate-22; only pages allow it.
- [[oc-mapping-literal-leak]]: OpenConnector mapping — absent source key on a bare dot-path writes the LITERAL path string into the target; use |default() Twig form
- [[one-nullable-flag-carrying-three-meanings-spins-forever]]: A nullable boolean that means 'still loading', 'nothing to ask' and 'every ask failed' renders as a spinner with no exit. pipelinq's blast traffic block sat on Loading forever whenever the blast list was empty, and its e2e test only passed on another test's leftovers.
- [[openbuild-schema-designer-41-fixes]]: openbuild #41 (builder Schemas UI) — the 4 real defects behind it, OR register-PATCH-by-id-only, the loading-race empty-state pattern, and npm run dev = 24s vs 40min
- [[opencatalogi-clean-install-wizard-blocker]]: Clean app-store OpenCatalogi install is unusable — broken setup wizard + no auto-register-setup; rescue via GET /api/settings/load
- [[opencatalogi-publishing-dcat-model]]: How OpenCatalogi publishing + DCAT-AP actually work (publicatiedatum RBAC, catalog scope, hasDcat, DCAT as harvest-format not schemas)
- [[openconnector-cloudevent-guard-compared-ids-to-slugs]]: openconnector's CloudEvent recursion guard compared numeric ids to slugs, so it never fired: 255 events per create, 45,398/45,715 rows self-generated
- [[openregister-cannot-scope-which-properties-a-public-create-may-set]]: A schema with authorization.create [\"public\"] lets an anonymous caller set EVERY property it declares, including status and assignee fields; readOnly is a documented no-op on create.
- [[openregister-drops-undeclared-properties-on-save]]: OpenRegister silently discards any property the schema does not declare. The write returns 200, the object comes back, the field is simply gone. Hit twice on 2026-09-01: reviews lost their author and moderation status, and a WBS task lost its phase link.
- [[openregister-limit-meant-three-different-things]]: OpenRegister's `_limit` answered differently on each of its three read paths — 0 meant no rows, one row, or 200 rows — and a non-numeric value became LIMIT 0, so a typo returned a confidently empty list with HTTP 200
- [[or-object-roundtrip-save-gotchas]]: OpenRegister read-modify-write (getObject → mutate → saveObject) corrupts data on save; normalize before persist and don't trust the in-memory entity after save
- [[or-objectservice-api]]: OpenRegister ObjectService real public method names — agents invent wrong ones; PHPStan can't catch it
- [[or-organisation-is-uuid-not-nc-group]]: OpenRegister multi-tenancy _organisation is an OR Organisation UUID, NOT an NC group id
- [[or-relations-and-related-widget]]: How OR relation endpoints + nc-vue Related widget fit (and why they show nothing on shillinq); 3 planned changes
- [[pipelinq-detail-grid-and-rebuild-gotchas]]: How to build communication-first grid detail pages in the pipelinq/nc-vue manifest, plus the rebuild + cache-bust traps that waste hours
- [[pipelinq-entity-sidebar-email-tab-gap]]: Why the email leaf has no tab on pipelinq lead/contact sidebars — manifest open-enum mode ignores schema linkedTypes
- [[pipelinq-translatable-render-and-chart-reference-labels]]: pipelinq dashboard JSON-name/UUID-label fixes + OR object-i18n redesign decisions (2026-07-03)
- [[portaliq-anon-rate-limit-empties-signed-in-blocks]]: portaliq's collection endpoint had AnonRateLimit 60/min per IP and portal bearer sessions count as anonymous, so after 3-4 page loads every block rendered 'Geen items' from a 429; parallel checkers share one Docker IP
- [[portaliq-collections-render-one-flat-object-per-row]]: A portaliq collection row is always one object with top-level fields only (no nested expansion, no _extend), so leaf apps ship flat readable copies; plus render:user, rowWhen, cell widgets and default-page rules
- [[portaliq-dev-login-mints-low-trust-so-guardian-pages-vanish]]: portaliq's devLogin hard-codes trust 'low'; learniq's guardian collections and actions declare minTrust substantial, so a dev-login guardian gets 3 near-empty pages instead of 14 and it looks like a regression; sign in through the DigiD stub instead
- [[portaliq-guardian-invitation-and-account-join-rules]]: How learniq invites a guardian into portaliq (mail link or letter code, single redeem at substantial trust) and the security rules for joining or moving an existing account, from the 2026-10-05..09 reviews
- [[portaliq-read-state-while-integriq-sends-relaystate]]: portaliq read the broker relay state as 'state' while integriq sends 'relayState', so every broker sign-in failed silently (fixed portaliq #1044); integriq's DigiD envelope also carries no email, so broker-only parents cannot claim an email invitation
- [[portaliq-resident-session-is-per-origin-so-one-host-serves-the-portal]]: A portaliq resident session is a bearer token in the tab's sessionStorage, keyed by origin, so a portal must live on one host (mijn. redirects to the main domain); a Nextcloud app also cannot answer at the instance root, so a portal domain's / needs a redirect in app start-up code
- [[portaliq-scope-check-cast-a-list-field-to-array]]: portaliq compared a scope field as a string, so a list-valued scope field (children, guardian refs) cast to 'Array' and every row OpenRegister correctly returned was dropped; fixed in portaliq #750
- [[postschemachange-never-runs-on-a-fresh-install]]: A Nextcloud migration's postSchemaChange is skipped entirely on a first-time install, and the migration is still recorded as executed — so any data copy or DDL living there silently never happens and never retries
- [[probe-the-spa-catch-all-do-not-grep-routes-php]]: Before moving an app off hash routing, REQUEST a sub-path and read the status — grepping routes.php for catchAll/AppHost named the wrong app. larpinq 404s; zaakafhandelapp (which the grep flagged) is fine.
- [[procest-history-router-widget-urls]]: procest vue-router is history-mode; dashboard widgets must emit history URLs (not hash) or they land on the dashboard
- [[publications-need-publicationdate-to-be-anonymously-visible]]: OpenCatalogi publications are anonymously readable only via a conditional rule on publicationDate — seeded rows without one are invisible to visitors and perfectly visible to the admin who seeded them
- [[publicpage-does-not-mean-anonymous]]: #[PublicPage] means 'no Nextcloud session', not 'intended anonymous' — a third population authenticates itself (JWT) and reads OpenRegister with no NC identity, which both a public rule and an authenticated default get wrong
- [[referencetype-must-be-the-integration-id]]: A schema property's AD-18 `referenceType` MUST be a registered integration id, not a semantic word. The validator throws on a miss — but nothing calls it, so a wrong value is inert until the day it is wired.
- [[sabre-allprop-propfind-never-carries-nextcloud-version-author]]: An allprop PROPFIND returns only Sabre's seeded DAV: properties, so nc:version-author never arrives and a parser with a || 'Unknown' fallback shows Unknown on every file version
- [[seeded-row-invisible-org-scoped-read]]: A repair step that seeds a row with no organisation writes an orphan invisible to every tenant — the write succeeds, the read is org-scoped, and the step's own idempotency check sees the orphan and never re-seeds.
- [[share-the-contract-not-just-the-component]]: Sharing a UI component but NOT the API contract it feeds guarantees drift. OpenBuild + OpenRegister shared CnSchemaFormDialog yet each wrote its own save — the same 409 bug had to be fixed twice. Fixed: nc-vue src/utils/schemaApi.js (beta.206).
- [[strip-a-field-then-write-null-over-it]]: A field stripped for security was also listed in the write-column map, so the strip became an explicit NULL write that DESTROYED the stored value on every save
- [[stub-must-mirror-the-real-class-method-surface]]: A test stub whose method surface drifts from the real class is green locally and red only in CI — PHPUnit picks addMethods/onlyMethods on exactly that difference
- [[the-accepted-grammar-must-be-the-executable-one]]: 24 fleet notification filters were accepted at save time and matched nothing at run time, because one grammar was enumerated twice and the two disagreed
- [[the-demo-dataset-shipped-360-dangling-references]]: dossiq's demo set had ALL 360 uuid references as the 00000000-0000-4000-8000 placeholder; nothing noticed because the demo import itself never landed until 2026-09-04
- [[the-filters-query-param-is-inert-in-useobjectstore]]: `_filters[field]` passed to useObjectStore.fetchCollection never filters: OpenRegister reads a BARE field name. 41 dossiq call sites were silently unfiltered, including 'My Tasks' returning every user's tasks.
- [[the-flows-page-types-are-deprecated-in-nc-vue]]: nc-vue deprecates the `flows` and `flow-detail` page types; canonical is index+entitySource plus `flow`.
- [[the-isnull-filter-operator-is-dead-over-http]]: OpenRegister's `_isnull` filter was dead because the operator was missing from the mapper's vocabulary, not because of the strict comparison that looks like the bug; fixed 2026-09-04
- [[the-link-lives-on-the-child-not-the-parent]]: dossiq caseType has NO statusTypes property — every statusType carries a caseType back-reference; reading the parent for a child list returns empty and refuses every status move, and unit tests written to the assumption pass
- [[the-object-store-save-is-a-put-so-a-form-edit-wipes-unedited-keys]]: dossiq's object store saveObject sends a PUT that replaces the whole row, so editors that rebuild a row from their form dropped keys the form does not show; write the stored row with the edited keys laid over it, or PATCH only changed keys.
- [[the-page-actions-menu-always-carries-refresh]]: CnActionsMenu renders Refresh unconditionally with showRefresh defaulting true, so any app-declared Refresh ships a duplicate; gate-104 now catches it.
- [[the-schema-slug-is-not-the-seed-key]]: A register seed's schema KEY is often not the registered slug; a declarative widget naming the key renders an empty card with no error.
- [[twig-autoescape-corrupted-every-credential]]: openconnector's CallService rendered header/config values through a Twig Environment with default HTML autoescape — any secret containing & < > \" ' went out corrupted; misread for a full session as an xxllnc server-side Digest requirement
- [[two-branches-bumping-a-schema-to-the-same-version-merge-silently]]: When two branches bump the same OpenRegister schema (or app) to the same version, git merges them without a conflict and one change loses its version step, so on an instance that imported the other its fields never deploy; re-bump above development after every merge
- [[two-routes-with-the-same-controller-action-are-one-route]]: Two routes with the same controller#action are one route, and the last one wins
- [[validatemanifest-refuses-a-dashboard-page-holding-one-full-width-custom-widget]]: nextcloud-vue's validateManifest rejects a dashboard page whose only content is one full-width body widget that is not a library built-in, as a custom page in disguise (ADR-036), so the most natural first edit in a widget editor fails validation

<!-- MEMBERS:END -->
