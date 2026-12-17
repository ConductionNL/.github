---
name: hub_build-deps-e2e
description: "Build and boot traps, npm/composer/registry and dependency traps, running E2E suites"
metadata:
  node_type: hub
  type: reference
  originSessionId: 46226890-e14f-4d0a-b1e4-6959beebbddd
  modified: 2026-08-21T12:53:44.352Z
  visibility: public
---

# Build, dependencies & E2E

**Belongs here:** builds, bundles, package versions and registries, how E2E runs are set up and kept honest.
**Not here:** what a test asserts → [[hub_tests-that-cannot-fail]]; the local box itself → [[dev-environment]]

## Build/boot
- 🔴🔥**A SUPPLY-CHAIN COOLDOWN MAKES THE LOCK LAG ON PURPOSE** → [cooldown-lag](reference_a-supply-chain-cooldown-makes-the-lockfile-lag-on-purpose.md). ⚠️**regenerating the lock DISABLES it.**
- 🔴🔥**LOCAL AND CI CHECKED DIFFERENT INTERFACES** → [detail](evergreen-refs.md#local-and-ci-checked-different-interfaces-buildboot). 🔑**ALL legs failing identically = environment.**
- 🔴🔥**A SMALLER BUNDLE THAT NEVER BOOTS** → [splitchunks-boot](reference_splitchunks-without-script-tags-breaks-boot.md). 🔑**grep the BUILT entry for its chunk names; SIZE ≠ BOOT.**
- 🔴🔥**AN ESM-ONLY MAJOR KILLS A DIRECTORY ALIAS** → [esm-alias](reference_an-esm-only-major-needs-an-explicit-entry-alias.md). 🔑**`jq '{type,main,module,exports}'` FIRST.**
- 🔴🔥**A PARTIAL `vi.mock` IS SILENT UNDER CJS, FATAL UNDER ESM** → [partial-mock](reference_a-partial-vi-mock-is-silent-under-cjs-and-fatal-under-esm.md). 🔑**spread `importOriginal()`; read the TEST count.**
- 🔴🔥**A COVERAGE DROP CAN BE THE RULER (physical vs executable lines)** → [coverage-ruler](reference_a-coverage-drop-can-be-the-ruler-not-the-tests.md). ⚠️**recalibrate only where the gate FAILS.**

## Dependency & registry traps — [detail](evergreen-refs.md) · [archive](archive_memorymd-compaction-2026-08-21.md)
- 🔴🔥**A VENDORED SINGLETON BLANKS THE APP WHILE `npm ls` SHOWS ONE COPY** (nc-vue inlines dexie) → [vendored-singleton](reference_a-vendored-singleton-blanks-the-app-and-npm-ls-shows-one.md). 🔑**blank page + green CI = runtime abort, OPEN THE CONSOLE.** nc-vue#719.
- 🔴🔥**`npm audit` `fixAvailable` CAN PROPOSE AN ANCIENT DOWNGRADE and `npm install` applies it** → [fixavailable-downgrade](reference_npm-fixavailable-can-propose-an-ancient-version.md). 🔑**`npm view <pkg> version` FIRST.**
- 🔴🔥**nc-vue WIDGETS SELF-REGISTER from their own `index.js` — central-registry grep makes 65 working widgets look dead** → [self-register](reference_a-widget-key-can-self-register-so-grep-misses-it.md). 🔑**grep components/*/index.js, then CONFIRM IN A BROWSER.**
- 🔴**`@vitest/ui` peers vitest EXACTLY** (solo bump silently no-ops) · **cyclonedx 6 demands a clean `npm ls`** the stylelint chain can't give.
- 🔴**eslint-config 9 ⇒ eslint ≥10 ⇒ ALL eslint-8 plugins must go; a parse failure counts as ONE finding, Vue layer unchecked.** 🔑**proof = REAL Vue rule findings.**

## E2E discipline
- 🔴🔥**A SPEC THAT RESETS *SERVER*-SIDE STATE FAILS *OTHER* SPEC FILES** → [server-reset](reference_server-side-reset-contaminates-parallel-workers.md). ⚠️**`workers:1` still contaminates.**
- 🔴🔥**PASSES WARM, FAILS COLD = AMBIENT STATE** → [ambient-state](reference_an-e2e-spec-that-depends-on-ambient-state.md). 🔑**seed your own fixture; an API-accepted seed may be UI-unopenable.**
- 🔴**A TESTID CAN MARK A SIBLING, NOT THE ROOT** — NcDialog buttons live in the `#actions` SLOT; `waitForResponse` (timer starts at CREATION) rejects first and blames the response.
- **nc-vue publishes only from main+beta** · **deep links need `gotoAppRoute`** → [flow-editor](reference_flow-editor-consolidation-2026-08-19.md).

## A barrel's own `export {}` lines are not its export surface

2026-09-23, hit independently by two lanes during the nextcloud-vue 2.x revert.
Checking "does the new version still export everything this app imports" by
parsing the package's own export statements reports **false missing**:

- launchpad imports 13 `Nc*` components (`NcButton`, `NcDialog`, `NcModal`,
  `NcSelect`, `NcTextField`, …) from the **conduction** barrel. They are not in
  its own exports; they arrive through line 3, `export * from '@nextcloud/vue'`.
- learniq hit the same thing with `NcButton` and `NcCheckboxRadioSwitch`.

A name-list check would have stopped both apps on a downgrade that was fine.

🔑 Check against the **union** of the barrel's names and the re-exported
package's resolved export set (`@nextcloud/vue` 9.11.0 contributed 140 names),
or better, let the **build** answer: zero `Module not found`, zero
`Attempted import error`, zero `was not found in` warnings. The static check
answers about the barrel; the build answers about the module graph, which is
the question. Same family as
[[the-instrument-answers-about-something-adjacent]].

Two more from the same day, both cheap to re-check and both stale in the repo:
workflow comments in shillinq and opencatalogi claim named `check:*` legs fail
on that tree. They pass. A comment asserting a gate is red is not evidence the
gate is red.

## Added 2026-09-23
- 🔴🔥**A PRESET STATIC-ASSET CHANGE DOES NOT REACH THE BUILD UNTIL `node_modules/.cache/webpack` IS CLEARED**: `rm -rf build .docusaurus` is NOT enough. I fixed `canal-footer.css` in the preset, confirmed the fix in `node_modules` (2 hits), and the built `build/lib/` kept emitting the OLD file through two clean rebuilds, so the measurement said the fix had not worked. `rm -rf node_modules/.cache build .docusaurus` fixed it. 🔑 the tell is a SIZE difference between `node_modules/<pkg>/static/<f>` and `build/<f>`; diff those two before concluding a static fix is a no-op. CI is unaffected (fresh install), so this only lies locally.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (78)

- [[no-mail-mime-parser-4x-in-openregister]]: Ruben 2026-09-27 - openregister stays on zbateson/mail-mime-parser 3.x; do not move it to the 4.x major
- [[a-bare-angle-tag-in-docs-markdown-breaks-the-docusaurus-build]]: A literal <word> outside backticks in a Docusaurus .md page is read as an unclosed MDX/JSX tag and fails the whole docs build (end-tag-mismatch); [skip ci] merges hide it until documentation.yml is dispatched
- [[a-built-manifest-fails-a-key-the-installed-nc-vue-schema-lacks]]: check:manifest on src can pass while the BUILT full and simple manifests fail validation against the installed nc-vue schema, so a head that uses a key from an unreleased nc-vue must be held, and the shipped schema copied into tests/schemas on the bump.
- [[a-bundled-require-dev-symfony-console-breaks-every-occ-on-nc35]]: An app whose vendor/ still carries dev dependencies ships symfony/console 6.x, which wins the autoload race on Nextcloud 35 (core calls addCommand from Console 7) and breaks every occ command on the instance; the fix is packaging --no-dev, not composer replace
- [[a-cooldown-of-zero-is-not-a-cooldown]]: The fleet's npm supply-chain cooldown was inert in 15 of 18 repos — min-release-age=0, no exclusion, and an engines.npm that admits an npm which does not implement the option at all
- [[a-coverage-drop-can-be-the-ruler-not-the-tests]]: coverage-v8 v1 counted every physical line; v4 counts executable lines, so the same suite reports 20 points lower
- [[a-fresh-learniq-school-portal-install-needs-operator-steps]]: A fresh learniq school-portal install (proof instance :8092, 2026-10-06) needs slow example-set loads, a mandatory occ maintenance:repair, an issuer set by occ config, and has no eHerkenning stub
- [[a-freshly-published-npm-version-can-404-on-its-tarball-and-a-caret-range-moves-mid-run]]: Right after nextcloud-vue publishes, registry metadata is live while the tarball still answers 404, and a ^x.y range in a lane's lockfile silently resolves to a newer release published mid-run.
- [[a-generated-file-that-is-committed-rots-invisibly]]: When every consumer regenerates a committed generated file first, the committed copy can drift arbitrarily with nothing going red — the regeneration that keeps the build correct is what makes the drift invisible
- [[a-library-bump-pr-must-run-the-full-vitest-not-only-touched-specs]]: A dossiq nextcloud-vue bump that ran only the touched specs merged green while an untouched node-environment spec started failing at load ('window is not defined').
- [[a-partial-vi-mock-is-silent-under-cjs-and-fatal-under-esm]]: vi.mock factories that omit exports work under CJS and throw under ESM, so an ESM major surfaces years-old incomplete mocks
- [[a-second-docusaurus-build-in-the-same-folder-reads-the-first-builds-output]]: Running docusaurus build twice in a Conduction doc site without clearing fails "Can't resolve '@site/build/img/ai-disclosure/PROVENANCE.md'" because the preset's static PROVENANCE.md lands in build/ and the second build picks it up; CI (fresh checkout) never sees it
- [[a-stale-jest-transform-cache-gives-false-unexpected-token-reds]]: A lane on 10 Nov 2026 saw jest suites fail with `Unexpected token 'export'` that came from a stale jest transform cache under /tmp, not from the code; a `--no-cache` run cleared them
- [[a-supply-chain-cooldown-makes-the-lockfile-lag-on-purpose]]: `.npmrc min-release-age` (npm 11+) makes the lock DELIBERATELY lag the registry; npm 10 ignores the setting, wants the newer version, and reports the good lock as out of sync — 'Missing: vite@8.2.2 from lock file'. Regenerating the lock silently disables the cooldown.
- [[a-two-way-l10n-merge-silently-reverts-words]]: Merging development into an integration branch with a 'theirs wins' l10n key merge silently put back old Dutch for 5 words (learniq, 4 Nov 2026); use a 3-way key merge
- [[a-vendored-singleton-blanks-the-app-and-npm-ls-shows-one]]: nc-vue vendors dexie INSIDE its dist; a version mismatch aborts boot and blanks the page, while npm ls reports exactly one copy and every CI check stays green
- [[a-widget-key-can-self-register-so-grep-misses-it]]: 28 nc-vue widget components self-register their key from their own index.js — grepping the central registerDashboardWidgets.js finds ~6 and makes working widgets look dead
- [[admin-build-deletes-sibling-bundles]]: A webpack config with output.clean deletes sibling bundles built by other configs into the same js/ dir; the page then renders an empty mount div with NO console error
- [[an-app-that-leads-openregister-on-dexie-goes-dark]]: Dexie throws at module init when two versions load on one page, and openregister's integration-global bundle is on EVERY page: portaliq and pipelinq both rendered as bare chrome on 4.4.6 against openregister's 4.4.5.
- [[an-e2e-spec-that-depends-on-ambient-state]]: Four launchpad e2e specs were red for months because they needed a dashboard nothing seeds — they passed on a warm rig and failed on a cold one, and the failure never named the cause
- [[an-esm-only-major-needs-an-explicit-entry-alias]]: A webpack directory alias stops resolving when a package goes ESM-only, and the error reads as a missing dependency
- [[an-ncvue-import-missing-from-the-entry-renders-nothing]]: Importing a component from @conduction/nextcloud-vue that exists in its source but is not exported from the package entry gives undefined; Vue renders an empty page with no error and webpack only warns 'export was not found' while exiting 0
- [[an-ncvue-version-number-can-predate-the-merge-you-need]]: The next nextcloud-vue version number is not proof it contains your PR: 2.63.0 was published three hours before #1337 merged, and the release with it was 2.64.0; also npm lists a new version minutes before its tarball downloads (404)
- [[compdiff-health-gate-assumes-a-complete-window-and-a-browser]]: COMPDIFF/env.sh gates every board on a health check that needs procest HEAD to equal its build stamp, so a partial refresh window holds each board for 30 minutes or fails it; and COMPDIFF/pw-browsers can be empty.
- [[compdiff-runs-feed-the-screens-stats-page]]: round6/COMPDIFF/runs/* (even old rounds like r19b-r24, pq1, dd1) are inputs to design-system build_status.py; deleting them for disk silently drops boards (dd1 = 76 decidiq boards) from the /screens stats
- [[composer-install-in-a-hard-linked-vendor-writes-into-every-clone]]: Running composer install inside a vendor/ made with `cp -al` rewrites the shared inodes, so every clone hard-linked to the same vendor gets the new autoload files and can break
- [[consumer-splitchunks-defeats-ncvue-lazy-chunks]]: A consumer's splitChunks cacheGroup with chunks:'all' hoists nc-vue's async-imported modules into the eager shared chunk, silently destroying code-splitting
- [[docusaurus-preset-accepts-react-19-from-3-54]]: @conduction/docusaurus-preset 3.54.0 (design-system #1458, 9 Dec 2026) is the first with peer react ^18 || ^19; a doc site moves to React 19 by bumping react, react-dom, @docusaurus/* ^3.10.2 and the preset ^3.54.0 together. portaliq docs is the pilot (#4089).
- [[docusaurus-stale-cache-manufactures-a-phantom-bug]]: Editing a package under node_modules and rebuilding Docusaurus silently ships the OLD code unless node_modules/.cache is cleared too — the stale build looks exactly like a bug in the new code
- [[filinq-signer-identity-e2e-needs-two-instance-changes]]: filinq's signer-identity e2e runs its own mock OIDC server whose back-channel needs an imported cert and allow_local_remote_servers; the classifier refuses both, so Ruben must run them, else two scenarios report skipped
- [[flow-editor-consolidation-2026-08-19]]: Flow editor consolidation shipped to development — state, transition shims, and the five traps it surfaced
- [[gridstack-dual-package-zero-width-items]]: nc-vue shipped gridstack as a dependency not a peerDependency — consumer's v12 CSS + nested v10 JS made every dashboard grid item 0px wide, with no error
- [[hermiq-graph-builder-local-lib-path-and-bindmount]]: Building/deploying the hermiq Vue-3 graph builder — which nc-vue checkout to point LOCAL_LIB_PATH at, and why PHP edits in the worktree are never live
- [[ignore-platform-reqs-discards-config-platform]]: composer --ignore-platform-reqs also discards config.platform.php, so the solver stops respecting the app's declared PHP floor and can write a lock that cannot install in CI
- [[kotlin-native-renames-symbols-in-the-swift-header]]: Kotlin/Native exports to Swift under changed names (nested classes as Outer.Inner, a top-level newX as doNewX); check every Swift reference against the generated header in one pass instead of one CI compile per name
- [[lane-clones-share-dependencies-through-deps-sh]]: Lane clones get node_modules/vendor in seconds from ~/memcap-work/screens/round6/tools/deps.sh (lockfile-keyed read-only cache) instead of queueing npm ci/composer install in heavy.sh
- [[launchpad-release-tarball-lacks-data]]: The launchpad release tarball leaves out data/ (demo seed, showcases, mijn-werkdag template), so launchpad:demo:load and templates fail on any release or App Store install
- [[llphant-ollama-think-false]]: Two composer-patches against theodo-group/llphant — (1) inject think:false + keep_alive:-1 on every Ollama call, (2) emit `{}` (not `[]`) for object-typed params with no nested properties so Ollama doesn't reject the tool schema.
- [[lti-1p3-live-round-trip-rig]]: How the learniq + integriq LTI 1.3 grade round trip was live-tested on 2026-09-30: packback reference tool with 4 PHP workers, a dedicated pull service user (Ruben's choice), temporary settings reverted after each run
- [[mdx-block-jsx-and-autolink-break-hydration]]: Two MDX constructs silently break React hydration on a green Docusaurus build — a block-level JSX tag whose children span lines, and a bare email/URL inside an <a>
- [[ncvue-app-lib-resolution-and-beta-publish]]: How Conduction apps resolve @conduction/nextcloud-vue (local src vs published beta) and how the nc-vue beta npm package publishes
- [[ncvue-beta165plus-vue27-interop-break]]: nc-vue beta.165+ crashes Vue-2.7 consumers at mount (vue-codemirror6 Vue.util.warn + password-confirmation axios); why pipelinq is pinned at beta.164
- [[ncvue-chunked-esm-unconsumable]]: nc-vue's chunked-ESM `module` entry (beta.168+) broke consumers two ways — missing leaflet images (fixed, beta.185) and async-chunk 404 under custom_apps (needs publicPath:'auto' in EVERY consumer)
- [[ncvue-css-entry-shipped-no-scoped-styles]]: nc-vue's published css/index.css shipped ONLY unscoped globals — every dist-consuming app rendered components with data-v-* attrs and no rules; fixed beta.190
- [[ncvue-css-entry-sideeffects-drops-scoped-and-leaflet]]: nc-vue's ESM barrel CSS import is tree-shaken away (dist/esm/index.js isn't in sideEffects) — consumers lost ALL scoped component CSS + Leaflet's vendor CSS. Fixed in
- [[ncvue-dashboard-widget-tree-shake-and-chunk-css]]: nc-vue dashboard \"Widget not available\" = sideEffects tree-shaking; chart date-chip squish = scoped-CSS scope-id mismatch in chunked builds; blank dashboard = lazy-chunk publicPath under /custom_apps
- [[ncvue-dist-sideeffects-treeshake-empty-render]]: Published nc-vue 2.x dist gets its render-attach wrappers tree-shaken by webpack (sideEffects misses *.vue.js) — every Cn component renders as a silent comment node; fix = webpack sideEffects module rule
- [[ncvue-fix-needs-every-consumer-rebuilt]]: An nc-vue component fix (e.g. CnFilesWidget/CnDetailPage) only appears in an app after THAT app is rebuilt against the new beta — each consuming app bundles its own copy
- [[ncvue-fleet-aliases-shared-src]]: All fleet apps webpack-alias @conduction/nextcloud-vue to the shared ../nextcloud-vue/src, so a src fix reaches every app on rebuild without a version bump; the published dist fails procest's webpack build.
- [[ncvue-jest-globalsetup-compiled-validator]]: nc-vue tests/schemas failing for no reason = stale/missing gitignored validateManifestV2.compiled.js. Fixed by a jest globalSetup (ncvue#183) — but know the symptom, it wastes time.
- [[ncvue-openbuild-glyph-two-lines-and-procest-build]]: OpenBuild edit-button glyph was a cube not layers — fixed on BOTH nc-vue lines; procest can't be naively rebuilt against the published vue3 dist
- [[ncvue-published-dist-vue-runtime-bug]]: procest built against PUBLISHED @conduction/nextcloud-vue dist crashes at runtime (Vue defineComponent undefined); LOCAL_LIB source build works
- [[ncvue-sideeffects-vue-scoped-css-dropped]]: nc-vue package.json sideEffects missing \"**/*.vue\" → webpack drops SFC scoped-style modules entirely in source-alias consumer builds (component renders unstyled)
- [[ncvue-standalone-validator-ajv-formats-crash]]: nc-vue's compiled manifest validator required ajv-formats at runtime; bundlers tree-shook it to {} → \"reading 'uri' of undefined\" white-screened every consumer SPA. Fixed 2026-07-12 (nc-vue
- [[ncvue-vue-demi-defineComponent-crash]]: nc-vue build — a whole consuming app goes blank with \"X.defineComponent is not a function\" (vue-codemirror6/vue-demi variant mis-resolution); fix = pin vue-demi to lib/v2.7 in rollup
- [[nextcloud-vue-jest-starts-its-own-build-when-dist-is-missing]]: In nextcloud-vue one jest test triggers a full library build when dist/ is absent, a hidden second build that doubled memory per lane during the October 2026 WSL crashes.
- [[npm-fixavailable-can-propose-an-ancient-version]]: npm audit's fixAvailable can name a version OLDER than the one installed — newman 6.2.2 -> '2.1.2' (published 2014); always check the release date before accepting
- [[npm-locks-a-github-shorthand-as-git-ssh-and-ci-still-installs-it]]: npm rewrites a github: (or https) git dependency to git+ssh:// in package-lock.json, but npm ci falls back to https for a public repo, so CI without an SSH key still installs it
- [[ocp-stubs-autoloaded-brick-the-instance]]: An app autoloading the nextcloud/ocp dev stubs shadows core OCP classes and kills the WHOLE instance with an
- [[openbuild-virtual-app-no-local-rebuild]]: Don't try to rebuild a deployed OpenBuild virtual app's JS bundle locally to swap nc-vue versions — it breaks the app
- [[openbuild-webpack-publicpath-custom-apps]]: NC webpack preset hardcodes publicPath=/apps/{id}/js/ but custom_apps apps serve from /custom_apps/{id}/js/ — async chunks return HTML, browser refuses on MIME, component renders blank. Fix: publicPath:'auto'.
- [[openregister-build-deps-legacy-peer]]: OpenRegister won't build under --legacy-peer-deps (webpack/sass are peer deps); --no-save reconciliation trap; PR linting is diff-scoped vs full-tree lint-check
- [[or-sabre-xml-shadows-core-breaks-all-dav]]: openregister vendors sabre/xml 4.1.0 while NC core ships 2.2.11 — its autoloader wins, so Sabre\\DAV\\Xml\\Service fatals and EVERY DAV request 500s, silently breaking Contacts + Mail (Vue apps fail to mount, blank page, no console error in Contacts)
- [[or-vendor-sabre-shadows-core-caldav]]: OpenRegister's include_once vendor/autoload.php (Application.php:356) loads its bundled sabre/xml 4.1.0 which shadows core's 2.2.11 → PHP fatal in all CalDAV (user_status/calendar 500 instance-wide). Durable fix = pin sabre/xml ^2.2 in OR composer.
- [[parallel-nc-vue-heads-that-change-the-schema-each-take-the-next-version]]: nc-vue heads that change the manifest schema each bump to the same next version with their own hash; the batch integrator must fold them into one version, re-record the sha256 over the merged schema and check the spec merge dropped no tests.
- [[phppresentation-cannot-install-next-to-openregister]]: No released phpoffice/phppresentation version is compatible with OpenRegister's phpspreadsheet, so openregister #4077 reads .pptx with ZIP and XML instead
- [[portaliq-build-terminated-by-its-embed-bundle-budget-not-the-sax-warning]]: portaliq's development build failed because its public embed bundle grew 88 bytes past a deliberate 164 KiB budget after an nc-vue update; the loud `sax`/Node `stream` message was only a warning and sent the first diagnosis the wrong way.
- [[procest-builds-against-sibling-ncvue-source]]: procest builds against the local ../nextcloud-vue/src checkout (USE_LOCAL_LIB), so WIP nc-vue dep bumps break its build
- [[procest-local-lib-build-break-dialogs]]: procest's default webpack build breaks on nc-vue local source (spawnDialog/@nextcloud/dialogs v3 vs v6); build with USE_LOCAL_LIB=false
- [[server-side-reset-contaminates-parallel-workers]]: An e2e spec that resets SERVER-side state gates the shell for every parallel worker on a shared backend — the failures land in OTHER spec files, and fixing the spec's own bugs widens the window
- [[speed-measuring-on-the-shared-box-needs-cpu-time-and-load-gating]]: On the shared local box a wall-clock speed A/B is noise (load 2-63 inflates measureLoad totals 2-5x); measure interleaved, with trace thread time, excimer for server time and a load-gated runner
- [[splitchunks-without-script-tags-breaks-boot]]: Adding webpack splitChunks with chunks:'initial' requires new <script> tags in the PHP templates — omit them and the app never mounts, while every size metric IMPROVES
- [[static-imports-pull-the-whole-library-into-every-entry]]: launchpad's 22 MB entry and 13-17 GB build came from static import chains (widget registry, shell dialogs, a dynamic import('@mdi/js') pinning all icons); fixed with lazyComponent() in nc-vue 2257 and launchpad 1583
- [[tables-cypress-component-tests-run-locally]]: nextcloud/tables Cypress component tests DO run on this laptop since 17 Dec 2026: the binary was missing (~/.cache/Cypress/15.21.1), `npx cypress install` fixed it; run with env -u ELECTRON_RUN_AS_NODE --browser electron
- [[toast-ui-bundles-its-own-dompurify-2-and-bypasses-the-patched-one]]: nextcloud-vue's markdown editor (toast-ui) sanitises with its own bundled DOMPurify 2.3.3, which Dependabot cannot see; nc-vue 24t2s pre-sanitises through DOMPurify 3, and raising nc-vue's DOMPurify peer floor to 3.4.17 was held because 15 apps would hit a peer conflict.
- [[vue27-pinia-vueuse-pin]]: Vue 2.7 Conduction apps must pin pinia ~2.1.x and @vueuse/core ~10.x — newer majors break the build via vue-demi
- [[vue3-apexcharts-proprietary-since-1-9]]: vue3-apexcharts stopped being open source at 1.9.0 — proprietary dual-licence with a $2M revenue cap that forbids sublicensing, shipping inside EUPL-1.2 apps via nc-vue
- [[vue3-webpack-exports-map-alias-and-publicpath]]: Two fleet-wide Vue 3 build traps: exports-map-only packages break Vue-2-era DIRECTORY aliases (234 resolve errors), and a wrong webpack publicPath returns 200 text/html instead of 404

<!-- MEMBERS:END -->
