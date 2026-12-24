---
name: hub_ui-layer-traps
description: "Frontend UI traps: layout, overlays, modals, CSS and theming, dark mode, accessibility, Vue rendering"
metadata:
  type: reference
  node_type: hub
  visibility: public
---

# UI-layer traps (moved verbatim from MEMORY.md, 2026-09-07)

**Belongs here:** anything you only see in the browser: rendering, styling, focus, a11y, component composition.
**Not here:** component platform contracts → [[hub_platform]]; E2E test mechanics → [[hub_build-deps-e2e]]

- 🔴🔥**A `position:fixed` OVERLAY INSIDE `#app-content` CAN NEVER OUT-Z-INDEX `.app-navigation`** → [fixed-loses-to-nav](reference_a-fixed-element-inside-app-content-loses-to-the-app-navigation.md). 🔑58 specs red; `<Teleport to="body">`.
- 🔴🔥**AN NcSelect DROPDOWN INSIDE A MODAL IS DRAWN *UNDER* IT** → [select-under-modal](reference_an-ncselect-dropdown-inside-a-modal-is-drawn-under-it.md). 🔑`appendToBody`; a menu that opens and is invisible is not a missing menu.
- 🔴🔥**A PER-USER MARKER IS SETTLED FOR ONE USER OF SEVERAL**: globalSetup settles admin; a spec logging in as `recipient` meets the mask → [per-user-marker](reference_a-per-user-marker-is-settled-for-one-user-of-several.md). 🔑settle in seed.sh with `occ user:setting`.
- 🔴🔥**A RUNTIME MANIFEST THAT *REPLACES* THE BUNDLED ONE BLANKED THE APP** → [runtime-manifest-blanks](reference_a-runtime-manifest-that-replaces-the-bundled-one-blanks-the-app.md). 🔑7 bytes vs 43,564.
- 🔴🔥**ADOPTING `CnAppRoot` BRINGS A SETUP WIZARD THAT MASKS EVERY CLICK** → [wizard-on-adoption](reference_adopting-cnapproot-brings-a-setup-wizard-that-masks-every-click.md). 🔑record the CHOICE in globalSetup, not the completion key.

## A host-mounted `CnObjectSidebar` gets NO object and NO schema unless you pass them (2026-09-08)

🔴 dossiq mounts `CnObjectSidebar` itself, in `CnAppRoot`'s `#sidebar` slot (the
decidesk pattern), so every prop the sidebar's tab widgets need must be
forwarded BY HAND. It passed `register` and `schema` — the SLUGS — and not
`objectSchema` / `objectData`, the resolved schema object and record.

A `data` sidebar tab renders `CnObjectDataWidget`, which builds its field list
from the schema OBJECT (`fieldsFromSchema` returns `[]` when `!schema.properties`)
and its values from the record. Given neither it renders
`.cn-object-data-widget__empty`, "No data available", on a record that is
perfectly fine. **dossiq's Tags tab could therefore never show a tag, and never
offer the Click-to-edit that adds a first one.** dossiq#2022.

🔑 `CnDetailPage` publishes both into the shared `objectSidebarState` for exactly
this purpose, under `schemaObject` and `object`, with the reason written on the
keys. The failure is silent: the tab renders, the panel is visible, and only the
FIELD COUNT is zero — so `toBeVisible()` on the panel passes and only a test
asserting content catches it.


## `folderSidebar.source: field` derives folders from the LOADED ROWS

2026-09-09, dossiq `case-type-authoring-extras:494`. `picking a folder narrows
the Case types index` failed for fifteen seconds on
`getByRole('button', { name: CATEGORY })`. The filter was fine. The folder button
had no reason to exist.

`CnIndexPage` resolves exactly four `folderSidebar.source` values, and its own
docblock defines `field` as **"distinct values of the CURRENT ROWS"** — not a
facet query over the collection. On an instance-wide bounded index under four
Playwright workers, this run's rows sit behind other runs' and its `category`
never enters the distinct set.

🔑 **Same family as [[a-spec-that-seeds-a-row-into-a-bounded-shared-list]], one
layer up: there the ROW was off the end, here the row being off the end removes a
CONTROL.** An absent control reads as an unbuilt feature, not as a paging artefact.

🔑 **`_order` is the only query param `CnIndexPage` reads back from the URL**
(JSON-encoded `{key, order}` list). Sorting `created` desc is the way to force a
freshly seeded row onto page one. There is no search escape hatch: `CnActionsBar`
renders its `<input type="search">` only behind `showSearch`, and that key is not
exposed through the manifest schema at all, so no app in the fleet sets it.

## Moved from MEMORY.md 2026-09-18 (index over budget)

- 🔴**A REGISTRY-MOUNTED MODAL WITH `open` DEFAULTING FALSE RENDERS NOTHING, NO WARNING**; gate-1 wants `@license` TAGS not SPDX lines; gate-110 wants the info.xml version moved with a repair step → [silent-modal](reference_a-registry-mounted-modal-with-an-open-prop-renders-nothing.md).

## Moved out of MEMORY.md on 2026-09-19 (verbatim, the section was over budget)
- 🔴**DOCUSAURUS `translate()` DOES NOT EXPAND ICU PLURALS**: the message source rendered to readers in both locales, no warning → [icu-raw](reference_docusaurus-translate-renders-icu-plurals-raw.md). 🔑two messages picked in JS; `themeConfig` is NEVER translated either.
- 🔴**FILES APP OFF ITS OWN PAGE: actions, New menu and Viewer load via events; the list, NC 34 sidebar and inline rename cannot**; a nested `@nextcloud/files` 3.x reads a dead global and the menu is silently empty → [files-app-reuse](reference_reusing-the-files-app-outside-the-files-page.md).

## Moved out of MEMORY.md on 2026-09-19 (verbatim, second rebalance today)
- 🔴**AN IDENTIFIER RENDERED WHERE PROSE WAS EXPECTED**: a guard's DI tag concatenated into the note beside a stage, so 366 fleet transitions could print a PHP class name, 107 with nothing else → [id-as-prose](reference_an-identifier-rendered-where-prose-was-expected.md). 🔑for every string on screen, name who WROTE it.
- 🔴🔥**`overflow-x: clip` HID 23 UNREACHABLE LINKS ON ALL 163 conduction.nl PAGES, no scrollbar, no symptom** → [clip-hides-overflow](reference_overflow-clip-turns-layout-overflow-into-unreachable-content.md) · a bare `1fr` has a min-content FLOOR, so "collapse to 1 column" silently fails (36×) → [1fr-floor](reference_a-bare-1fr-grid-track-refuses-to-shrink.md). 🔑`scrollWidth` reads CLEAN; assert REACHABILITY, name the clipper.

## Moved out of MEMORY.md on 2026-09-19 (index over budget; links kept verbatim)

- 🔴🔥**THE SITEMAP IS NOT ALL PAGES**: it omits `/nl/`, so three "all 163 pages" sweeps measured HALF the site and read green while 167 Dutch elements were invisible → [sitemap-not-all-pages](reference_the-sitemap-is-not-the-list-of-all-pages.md). 🔑derive the list from the BUILD dir.
- 🔴🔥**DARK MODE SHIPS TO EVERY OS-DARK VISITOR WHILE COMPONENTS SET INK FROM THE RAW PALETTE**: 1,362 elements under 1.5:1 on 121/163 pages, homepage h1 at 1.00; fixing INK alone made the navbar WORSE (1.29 on its white bar) → [ink-and-surface](reference_ink-and-surface-must-flip-together-in-dark-mode.md). 🔑flip both, and `color:` is a SUBSTRING of `border-color:`.
- 🔴🔥**AN A11Y CHECKER IS LENIENT UNTIL PROVEN OTHERWISE**: alpha dropped, translucent veils ignored, gradients skipped, content in a CLOSED `<details>` counted as visible, redirect stubs followed OFF-SITE → [checker-lenient](reference_an-a11y-checker-is-lenient-until-proven-otherwise.md). 🔑`Element.checkVisibility()` is the authority; keep a NEGATIVE control or the suite rewards reporting everything.
- 🔴🔥**VERIFY A COLOUR AGAINST EVERY SURFACE IT LANDS ON**: muted ink was "5.91:1" against the page ground and 3.13:1 on cards and code; the MIRROR fault is ink that flips under a surface that cannot (white on gold, 2.58:1) → [colour-surfaces](reference_verify-a-colour-against-every-surface-it-lands-on.md). 🔑a track's min ≠ a grid ITEM's min; `overflow-wrap: anywhere` ≠ `break-word`.

## Added 2026-09-22
- 🔴🔥**RETARGETING A BASE UTILITY CLASS IS A NO-OP WHERE COMPONENTS RE-DECLARE IT**: `.cg-yellow` fixed in brand.css, released as 3.50.0, rendered EXACTLY as before because 8 CSS modules set `.title :global(.cg-yellow)` (0,2,0 beats 0,1,0) → [utility-class-no-op](reference_a-utility-class-fix-is-a-no-op-where-components-redeclare-it.md). 🔑`grep -rn "global(.<class>)"` BEFORE changing a utility; and 2 of the 8 were RIGHT (fixed cobalt fill in both themes), the tell being that they already used nextcloud-CYAN where the themed six used nextcloud-BLUE.
- 🔴🔥**A CSS RULE CANNOT RETHEME PRISM TOKENS**: prism-react-renderer writes each token colour as an INLINE style, so `.token.comment {}` is a silent no-op; palenight also paints over `--ifm-pre-background`, so NO Conduction site shows the kit's cobalt-900 code block → [prism-inline-styles](reference_a-css-rule-cannot-retheme-prism-tokens.md). 🔑retheme via `themeConfig.prism` (the preset's `createConfig` merges caller themeConfig LAST). Two blind spots from the same pass: the colour-role lint cannot see inline `style={{}}` in MDX, and the sweep's focus check samples only `controls.slice(0,40)` per page (/academy/ has 179) — "not flagged" ≠ "passing".
- 🔴🔥**1.97:1 IS THE SIGNATURE OF A DARK FOCUS RING ON COBALT**, found FIVE times in two days (PartnerCard `.become` via `box-shadow:none` cancelling the halo, ContentTypeFilter `.chip`, HiddenGame `.openerButton`, 11 mini-game buttons, DetailHero citations). 🔑the site paints TWO rings so one always has contrast; any component that overrides `:focus-visible` with a SINGLE ring opts out. Now guarded by `docusaurus-preset/src/__tests__/focus-ring-contrast.test.js` (resolves each ring + the element's own bg through tokens.css, fails <3:1, mutation-checked). On a fixed cobalt fill pin the halo to `--c-white` (9.08:1); KNVB-on-cobalt is only 3.02:1 and KNVB-on-white 3.01:1, so neither ring alone is enough.
- [xcode-audit-contrast](reference_xcode-accessibility-audit-contrast-can-flag-passing-pixels.md): iOS `performAccessibilityAudit` flagged a 7.1:1 Edit button; measure the screenshot pixels before fixing or excluding a contrast finding.


## Moved from MEMORY.md (2026-10-09 compaction)
- 🔴🔥**A CLASS INSTANCE IN VUE `data()` IS A PROXY; GRIDSTACK'S `node.grid !== this` THEN DROPS EVERY DROP** → [vue-proxy-gridstack](reference_a-class-instance-in-vue-data-becomes-a-proxy-and-gridstack-drops-every-drop.md). 🔑`markRaw()`.

- 🔴 **A companion that injects OLD library CSS overrides every app** (hermiq, 13 Oct): a merged, released, bundled nc-vue fix still lost live to hermiq companion.css (nc-vue 2.57.3, `!important`) → [companion-old-css](reference_a-companion-that-injects-old-library-css-overrides-every-app.md). 🔑read the winning rule's source file before blaming the package.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (80)

- [[boards-for-restyled-apps-follow-the-real-dom]]: Ruben 16 Dec 2026 - boards for Nextcloud apps we only restyle with thematiq CSS (Talk, Files, Mail, Calendar, Tasks, Notes, Tables, Deck, Contacts, settings) must map every part to an element the real app renders, with a build map per app, so the design can be built pixel perfect
- [[button-text-never-underlined]]: Ruben (23 Oct) — text in buttons is never underlined and a link styled as a button never takes the link colour; thematiq's anchor rules (`a {text-decoration !important}`, `a:not(#header a){color:…link}`) cause it on <a> buttons
- [[design-system-playwright-check]]: User standing rule — local dev-server screenshot is mandatory before commit+push for any visual change to design-system pages
- [[house-styles-are-checked-on-a-default-page-set]]: Ruben 15 Dec 2026 - every thematiq house style is checked for working buttons and WCAG AA on a fixed default set of heavily used Nextcloud pages (Files, Talk, Notes, Tables, Calendar, Deck, Contacts, Mail, settings), not only on our own apps' boards
- [[no-accent-border-bending-round-a-corner]]: Ruben's ban (5 Dec 2026): no coloured side or accent border that bends round a rounded corner and tapers; it is the recognisable Fable/AI design tell. Applies to every screen, board, design system and movie.
- [[a-bare-1fr-grid-track-refuses-to-shrink]]: A mobile media query that collapses a grid to `1fr` silently fails to shrink, because an fr track carries an automatic min-content floor
- [[a-boolean-first-prop-type-casts-an-empty-string-to-true]]: In Vue, a prop typed `[Boolean, String, ...]` with Boolean first turns '' into true, so nextcloud-vue CnCellRenderer drew a check mark in every empty text cell of every table.
- [[a-class-change-restyles-the-whole-subtree-on-nextcloud]]: On any Nextcloud page a class change restyles the element's whole subtree (server.css `button:not([class^=vs__]) *`); visibility and inert do too. Hold state in a data attribute, hide with opacity + aria-hidden
- [[a-class-instance-in-vue-data-becomes-a-proxy-and-gridstack-drops-every-drop]]: Storing a GridStack instance in Vue 3 component data wraps it in a reactive proxy; handlers armed through the proxy fail GridStack's own `node.grid !== this` check against the raw instance, so drags snap back and nothing saves. markRaw() the instance.
- [[a-companion-that-injects-old-library-css-overrides-every-app]]: 13 Oct 2026: hermiq's companion injects its own 921 KB copy of nextcloud-vue CSS (built from 2.57.3) on EVERY Nextcloud page; its stale `!important` rules beat newer library fixes in every app with the same scoped hash
- [[a-css-display-rule-overrides-the-hidden-attribute]]: A stylesheet rule like label { display: block } beats the browser's own [hidden] rule, so code that sets hidden leaves the element on screen; keepiq's extension popup showed a stale Hours field and an empty account bar
- [[a-css-rule-cannot-retheme-prism-tokens]]: prism-react-renderer writes every code token colour as an inline style, so a .token.comment CSS rule is a silent no-op, and palenight also paints over the kit's own code-block background
- [[a-dark-token-on-body-never-reaches-an-alias-declared-on-root]]: thematiq: custom-property aliases declared on :root (files.css --tq-files-*) resolve at :root, so a set's dark value set on body never reaches them; set the dark tokens on :root, with :not(#x) to beat the generated dark file
- [[a-dashboard-hands-content-keys-to-widgets-as-attributes-and-they-override-the-widgets-own-props]]: CnDashboardPage binds a widget's content keys as attributes as well as passing content, so a key named like a prop of the widget's root component falls through and beats the widget's own binding.
- [[a-dev-only-guard-is-a-production-crash]]: Vue's setRef guards a null ref owner INSIDE an if (NODE_ENV !== production) block — the guard and its return are stripped from production, so the same defect is a warning in dev and a fatal TypeError in prod
- [[a-facts-source-sort-starting-with-at-never-fires]]: An nc-vue facts-widget source with sort \"@self.created\" never sends its request (any \"@\" string reads as an unfilled token), so the card silently shows its empty state
- [[a-fixed-element-inside-app-content-loses-to-the-app-navigation]]: A position-fixed overlay inside #app-content can never out-z-index NcAppNavigation, because it is trapped in a sibling stacking context
- [[a-haal-centraal-name-is-an-object-so-label-chains-render-object-object]]: A person record's name is a structured Haal Centraal block, so a hand-rolled first-truthy-key label chain shows [object Object]; use the shared display-name helper
- [[a-per-user-marker-is-settled-for-one-user-of-several]]: globalSetup settles the support dialog, walkthrough and wizard for the logged-in admin only, so any spec that logs in as a second user meets an unsettled mask
- [[a-pinia-on-action-observer-dies-with-the-component-that-created-the-store]]: A Pinia `$onAction` observer is removed when the component that first created the store unmounts, so nextcloud-vue plugins that remember the last list query lose it and later refetches drop page size and filters.
- [[a-registry-mounted-modal-with-an-open-prop-renders-nothing]]: A dossiq modal opened through the manifest's open-modal path (CnAppRoot cnOpenModal mounts the registry component with the action's props and nothing else) rendered nothing when its root was `<NcModal v-if=\"open\">` with `open` defaulting to false: no warning anywhere, the click handler ran, the dispatcher was happy. Also: gate-1 checks `@license`/`@copyright` docblock TAGS in lib/*.php, not SPDX lines; gate-110 wants `<version>` in info.xml moved whenever a migration or repair step is added; phpmd's class complexity ceiling is 50 inclusive
- [[a-relative-url-in-a-custom-property-resolves-against-the-using-stylesheet]]: A relative url() in a CSS custom property resolves against the stylesheet that uses the variable, not the one declaring it, so a token file's relative --nldesign-emblem-url 404ed in launchpad; declare it absolute
- [[a-runtime-manifest-that-replaces-the-bundled-one-blanks-the-app]]: launchpad's /api/manifest serves only the user's dashboards, so preferring it over the bundled manifest rendered an app with no pages at all
- [[a-scoped-css-hash-names-the-component-not-the-app]]: Attributing a blocking overlay by its Vue scoped hash (data-v-xxxx) pointed at hermiq, which was DISABLED; the overlay was portaliq's own manifest setup wizard. A shared hash and a grep of occ app:list both answer about something adjacent.
- [[a-utility-class-fix-is-a-no-op-where-components-redeclare-it]]: Retargeting a base utility class in brand.css rendered nothing, because eight CSS-module components re-declare the same class at higher specificity
- [[a-vue-data-that-reads-a-computed-kills-the-page]]: data() reading a computed throws during construction — and the e2e failure names the HOST PAGE, never the component that threw
- [[a-vue-number-input-hands-back-a-number-so-trim-throws]]: Vue gives a type=number input's v-model value back as a Number, so calling .trim() on it throws a TypeError and the save silently does nothing
- [[adopting-cnapproot-brings-a-setup-wizard-that-masks-every-click]]: Rooting an app on CnAppRoot opens the manifest setup wizard, whose dialog intercepts every click, even when the setup reports itself completed
- [[an-a11y-checker-is-lenient-until-proven-otherwise]]: Five ways a contrast and layout checker reported a clean site that was not: alpha, veils, gradients, closed details, and redirect stubs
- [[an-app-sheet-sidebar-rule-loses-to-workplace-layout]]: thematiq's workplace-layout.css styles the Nextcloud sidebar as :is(#content,#content-vue) #app-sidebar-vue (specificity 2,1,0); a css/workplace-apps/<app>.css rule without #app-sidebar-vue silently loses, and so does a token only it reads
- [[an-identifier-rendered-where-prose-was-expected]]: A schema field holding a machine id was concatenated into user-facing copy, so 366 fleet transitions could print a PHP class name to a user, 107 of them with nothing else in the note.
- [[an-index-page-without-columns-shows-every-raw-id]]: A learniq manifest index page that declares no columns shows every schema property, leaking pupil user ids, tenant ids and uuids; 41 pages did, and the column guard passed them because it read only declared columns
- [[an-ncselect-dropdown-inside-a-modal-is-drawn-under-it]]: NcSelect appends its menu to body at z-index 9999 while NcModal assigns itself a runtime z-index from 10005 up, so every select dropdown inside a modal is unclickable
- [[cnappnav-icon-monochrome-bridge]]: CnAppNav bridges Nextcloud icon-* menu classes to monochrome MDI (fix for blue icon-folder); deploy cache-bust gotcha.
- [[cnappnav-mdi-name-renders-nothing]]: An unregistered MDI menu icon renders NOTHING in CnAppNav (no fallback glyph) — 51 fleet entries were blank; legacy icon-* hid it because the CSS bridge covered those
- [[conduction-dialog-close-is-a-rounded-square-and-the-shell-is-full-bleed]]: Conduction dialog chrome and shell rules from Ruben's 13 Dec 2026 review, amended 14 Dec: the close button is a 36 px pointy-top HEX with a hex-following two-band focus ring drawn as clip-path evenodd pseudo-elements (Ruben overruled the 13 Dec rounded square), the backdrop is cobalt-900 as a layer at opacity 0.6 (never rgba), the shell is full-bleed (body-container margin and radius 0, no thematiq layout option yet), and the app-navigation primary button is as wide as the rows with 16 px above.
- [[core-button-css-outranks-scoped-rules]]: Nextcloud server.css paints every plain <button> on :hover/:focus with the primary light tone and a 3px end margin at specificity (0,2,1), beating a Vue scoped single-class rule; and --color-*-hover are solid-button hover shades, not soft pill grounds
- [[dark-twins-share-one-darktheme-part-per-family]]: A screens dark twin <Board>Dark is the light board with cn-d on the root and one shared DarkTheme<Family> part imported after its helmet; the flattener tokenises every hex, so inline overrides are [style*=\"background: #hex\"] and a bare [style*=\"color: #hex\"] also matches border-color.
- [[dashboard-clip-and-nesting-fleet-audit-2026-06-14]]: Fleet dashboard audit — CnStatsBlock KPI clipping + dashboard-in-dashboard nesting patterns, fix recipes, per-app status
- [[design-canvas-artboards-need-a-local-render-check]]: Design (canvas) artifacts cannot be screenshotted from here; a local flattener found a helmet CSS leak and 20 clipped frames on the first school canvas
- [[design-system-board-sources-five-traps]]: Editing design-system boards (screens-src/*.dc.html): sc-if treats the string 'false' as true, dc-import reserves the prop name, build.py --only strips screens.json, i18n.py extract drifts every catalogue, and heavy.sh queues a light build behind other sessions.
- [[design-system-capability-regeneration-and-caps-note-traps]]: Regenerating design-system capability and component data (capabilities.py, components.py as PRs #897/#900/#1021): a caps note with two or more commas inside a parenthesised remark tears into free capability tokens, a new board has no source for components.py until capabilities.py normalises its src, and merging main into a conflicting board PR means regenerate, never hand-merge.
- [[docusaurus-translate-renders-icu-plurals-raw]]: Docusaurus translate()/<Translate> only substitutes {placeholder}; an ICU plural renders its own source to the reader, silently, in every locale.
- [[gridstack-enabled-through-a-vue-proxy-never-ends-a-drag]]: CnDashboardGrid built in view mode and switched to edit called grid.enable() through Vue's reactive proxy: the widget moved, dragstart fired, but dragstop and change never did, so no drag was ever saved (launchpad, nc-vue #2224).
- [[headless-chrome-has-no-hyphenation-dictionaries]]: The headless Chrome used for board previews and compdiff on this box has no hyphenation dictionaries, so `hyphens: auto` on Dutch text shows a hard break in previews and measurements while a desktop browser hyphenates correctly.
- [[ink-and-surface-must-flip-together-in-dark-mode]]: Migrating text colour to dark-aware tokens without migrating the surfaces under it inverts the failure instead of fixing it, and made the navbar worse
- [[lasuite-parity-and-govt-theming]]: La Suite (Cunningham) pixel-parity for nldesign: deployed VIOLET theme differs from npm blue base in 539/593 :root tokens (brand+tinted neutrals+vivid semantics); brand-override.css now GENERATED as the color delta; Marianne FR-state-gated; icon packs per government
- [[leaflet-map-csp-and-tiles]]: Leaflet maps in NC apps need both leaflet.css imported AND an img-src CSP allowlist per tile host; OSM only worked incidentally via the optional NC 'maps' app.
- [[menu-entries-with-equal-order-follow-array-position]]: Sibling manifest menu entries with the same order are placed by array position (stable sort), so splitting a manifest into fragments silently reshuffled learniq's nav; only a pixel diff caught it
- [[most-thematiq-token-sets-did-not-fully-style-an-instance]]: Measured 2026-10-04: only 2 of 59 thematiq token sets were selectable (a stale SELECTABLE_SHIPPED_SETS constant), 41 of 52 sets define only --nldesign-* while portaliq's site reads --utrecht-*, 33 name fonts thematiq did not ship (Arial fallback), and the audit called every set complete
- [[nav-corner-sliver-ncvue839]]: White sliver at top of app-navigation (near collapse toggle) is an @nextcloud/vue <8.39.0 layout bug on Nextcloud <34
- [[nc-vue-scoped-css-and-button-weight-traps-in-board-look]]: Three nc-vue CSS traps seen in the board-look work: a scoped rule written in a different component than the element's never applies, NcButton's own position:relative beats a scoped position:absolute at equal weight, and border-radius 50% on an icon-only NcButton pads it huge.
- [[nc32-color-success-is-a-fill-not-a-text-colour]]: Since Nextcloud 32, --color-success and --color-error are light background fills; using them as text colour gives near-invisible badges, so pair each fill with its -text variable
- [[ncvue-card-widget-chrome-and-title-controls]]: KPI/stat dashboard tiles wrongly rendered chrome header (\"stat\") + Actions menu; Title control was unreachable for any typed widget. Fixed in ncvue#182.
- [[ncvue-dashboard-empty-state-vs-bodywidgets]]: CnDashboardPage showed \"No widgets configured\" AND rendered bodyWidget content at once — empty-state ignored hasBodyWidgets
- [[ncvue-nested-dialog-stacking]]: A dialog opened from a dialog painted UNDER its parent. Giving both masks the SAME z-index is not a fix — equal z-index falls back to DOM order, and NcDialog teleports to <body>, so order is a mount race. Fixed ncvue#193 → beta.200.
- [[ncvue-schema-editor-related-object-and-enum-wiring]]: nc-vue CnSchemaPropertyActions: multiselect NcActionInput must use @input (not @update:value) and needs {id,label} option normalization; enum add needs @submit (not @keydown.enter).
- [[ncvue-scoped-css-dup-bundle-hash-miss]]: nc-vue <style scoped> can silently not apply in consumer apps — data-v hash mismatch from duplicate lib copies; fix via global patches.css
- [[ncvue-usemodel-kebab-listener-silently-dead]]: CORRECTED 2026-08-02 — the kebab/camel diagnosis was WRONG. v9 field components die on the wrong NAME (`value` instead of `modelValue`); listener CASING is irrelevant.
- [[nextcloud-34-has-no-color-warning-light-so-the-fallback-always-wins]]: Nextcloud 34 defines no --color-warning-light, so `var(--color-warning-light, #fdf1d6)` always renders the fallback and a theme cannot change it; use an app or theme token that exists (--nl-color-orange-light via --cn-board-notice-bg).
- [[nextcloud-35-apps-render-under-content-vue-not-content]]: On Nextcloud 35 the Files root (and other Vue apps) is #content-vue.app-<id>, not #content.app-<id>: a theme rule written for #content silently never matches; write :is(#content, #content-vue)
- [[nextcloud-components-carry-hidden-margins-that-break-board-measurements]]: NcSelect (4px bottom margin), NcNoteCard (15px scoped margin), NcTextArea (68px minimum), NcInputField (2px wrapper padding) and NcActions (rounds the focused li) each add space the boards do not draw, and a one-class override loses to the scoped rule.
- [[nextcloud-core-css-beats-the-library-board-look]]: Several Nextcloud core and thematiq rules silently beat the library's board-look CSS (id-weight border-box, nowrap tables, sidebar toggle, navigation scrollbar, placeholder opacity), each needing a specific counter-rule.
- [[nextcloud-l10n-translate-silently-drops-a-plural]]: Calling translate(app, singular, plural, count) passes the plural string as the vars argument, which is ignored while %n is still substituted, so the text always renders singular ('2 widget found') and looks translated; use translatePlural
- [[nextcloud-prints-every-addstyle-before-every-addheader]]: Nextcloud emits every Util::addStyle() stylesheet before every addHeader() link, regardless of call order, so a theme layer linked as a header lands after all static stylesheets and reorders the cascade.
- [[nldesign-error-fill-foreground-contrast]]: nldesign inverts NC's --color-error semantics (saturated fill, not pale) so every NcButton type=\"error\" / NcChip error loses contrast; summer-breeze hit 1:1 (invisible Delete button). Fixed by css/error-contrast.css (nldesign#40).
- [[overflow-clip-turns-layout-overflow-into-unreachable-content]]: html/body overflow-x clip stops sideways drag and thereby hides every layout overflow as silently unreachable content, with no scrollbar and no symptom
- [[playwright-screenshots-freeze-infinite-css-animations-at-frame-zero]]: A Playwright screenshot of an infinite CSS animation shows its first frame, so an animated header looked broken; seek it deterministically with the Web Animations API (getAnimations, currentTime) instead of pause-plus-negative-delay.
- [[portal-content-clipped-by-nc-guest-content-no-scroll]]: A public NC SPA mounted in guest #content is clipped (overflow:clip, fixed height) — below-fold content is UNREACHABLE unless the app owns its own scroll; masqueraded as a Playwright \"element outside viewport\" flake
- [[primary-button-scope-repoints-color-main-text]]: thematiq component-scopes.css repoints --color-main-text on every primary button at the focus border colour (Zuiddrecht: 50% alpha blue), so anything on a primary button coloured with var(--color-main-text) looks disabled
- [[render-as-public-leaks-nextcloud-chrome]]: TemplateResponse::RENDER_AS_PUBLIC renders Nextcloud's own visible header (logo + instance title) above a white-label portal — invisible to every check that inspects the content area
- [[reusing-the-files-app-outside-the-files-page]]: What of Nextcloud's Files app can be reused on another app's page (actions, New menu, Viewer) and what cannot (the list, the NC 34 sidebar, inline rename), and the versioned @nextcloud/files scope that silently empties the menu when two majors are on the page
- [[scoped-global-with-descendant-compiles-to-the-global-alone]]: In a Vue <style scoped>, `:global(.x) .y { … }` compiles to `.x { … }`: the descendant is dropped, so the rule styles every .x on the page (humaniq #700 framed every dossiq board page)
- [[screens-org-name-follows-the-template-only-where-tagged]]: On /screens the chosen design system swaps the organisation name only in elements tagged data-sc-org (plus bare-name text since design-system #1141), using that design system's orgName; names inside sentences stay as drawn
- [[shillinq-setup-wizard-opens-on-load-and-looks-like-a-double-dialog]]: In shillinq an admin whose setup steps (such as demo data) are unmet gets the setup wizard on page load, so clicking another wizard ('Facturen genereren') shows two dialogs and reads as a wizard that opens twice.
- [[the-sitemap-is-not-the-list-of-all-pages]]: conduction.nl's sitemap.xml omits the /nl/ locale, so every full-site sweep that used it as the page list measured English only and reported green while Dutch was broken
- [[thematiq-link-and-widget-rules-beat-component-styles]]: thematiq's NL Design layer forces styles with high weight: a global link underline and colour with !important, a [class*='widget'] rule that paints every widget wrapper white at ID weight, and content:none !important on #header pseudo-elements; a component's own rule loses unless it matches that weight
- [[theme-js-swaps-every-bare-gemeente-zuiddrecht-and-data-sc-org-in-org-set-boards]]: On /screens, theme.js rewrites any text node that reads exactly "Gemeente Zuiddrecht" and every [data-sc-org] element to the chosen design system's orgName, also on kvk, rijkshuisstijl and frankendesk boards; keep a literal name with a non-breaking space or without the attribute
- [[verify-a-colour-against-every-surface-it-lands-on]]: A dark-mode token measured against one background and shipped onto six; plus the mirror fault, ink that flips under a surface that cannot
- [[xcode-accessibility-audit-contrast-can-flag-passing-pixels]]: iOS performAccessibilityAudit flagged an enabled Edit button whose pixels are 7.1:1; measure the screenshot before trusting or excluding a contrast finding

<!-- MEMBERS:END -->
