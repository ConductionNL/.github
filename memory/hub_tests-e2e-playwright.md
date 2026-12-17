---
name: hub_tests-e2e-playwright
description: "Playwright and browser e2e traps: locators that match the wrong node, masks that eat clicks, routes and auth, timing budgets, seeds and residue"
metadata:
  type: reference
  node_type: hub
  hub: hub_tests-that-cannot-fail
  visibility: public
---
# E2E and Playwright traps

**Belongs here:** a browser test that passed or failed for a reason other than the feature: selectors, accessible names, modal masks, page.route, goto/load, timeouts, seeds and leftover rows.

**Not here:** e2e runs that were cancelled, truncated or never started → [[hub_tests-runs-that-never-ran]]; red-proofs and mutation checks → [[hub_tests-assertions-and-mutation-checks]]; overlay and a11y UI traps in the product itself → [[hub_ui-layer-traps]]

## Masks and dialogs that eat clicks

- 🔴🔥**AN UNMET SETUP STEP OPENS THE WIZARD AND ITS `modal-mask` FAILS THE WHOLE SUITE**: decidiq 45 failed as click TIMEOUTS, cause was a 404 the seed PRINTED → [wizard-mask](reference_the-setup-wizard-modal-mask-fails-e2e-suites-wholesale.md). 🔑NEVER `dismissWizard()`: fix the SEED.

- 🔴🔥**A SEED WRITING ONE KEY OF TWO REOPENS THE WIZARD**: 36 specs died on `locator.click` timeout → [seed-one-key](reference_a-seed-that-writes-one-key-of-two-reopens-the-wizard.md). 🔑`cn-wizard-dialog` EATS POINTER EVENTS; URL-nav tests pass.

- 🔴🔥**THE SETUP-WIZARD MASK RE-ARMS ON EVERY VERSION BUMP**: key is `cn-setup-wizard-dismissed:<app>:<setup.version>` → [wizard-rearms](reference_the-setup-wizard-mask-re-arms-on-every-version-bump.md). 🔑only the app ROOT mounts it; ⚠️larpingapp handles it NOWHERE.

- 🔴🔥**`CnAppRoot`'s DEFAULT `CnSupportDialog` MASK EATS EVERY CLICK**: 62 of 147 specs → [support-mask](reference_cnapproot-mounts-a-support-dialog-that-masks-every-click.md). 🔑settle ONCE in globalSetup, per USER.

## Locators that match the wrong thing

Verbatim; the index kept a 📦 pointer.

- 🔴🔥**A NEW BODY TAB STRIP STEALS EVERY `getByRole('tab').first()`**: 6 labels gained a 2nd owner earlier in the DOM, so a sidebar spec silently drove the body strip and still PASSED → [tab-label-collision](reference_a-new-tab-strip-steals-every-getbyrole-tab-lookup.md). 🔑grep the suite for every label the strip will claim; scope to `aside.app-sidebar`.

- 🔴🔥**A `data-testid` LANDS ON THE COMPONENT'S ROOT, NOT ITS BUTTON**: NcActionButton's root is an `<li>`, so `el.click()` is a silent no-op and the spec fails 4 lines LATER on the dialog → [testid-root](reference_a-data-testid-lands-on-the-components-root-not-its-button.md). 🔑suspect the CLICK, not the timed-out assertion; `eslint src` never lints `tests/`.

- 🔴🔥**CLICKING `[data-cn-field="x"]` NEVER OPENS THE NcSelect INSIDE IT**: the run then times out on the OPTION 20s later, so you debug the fetch instead of the click → [field-wrapper-click](reference_a-data-cn-field-wrapper-swallows-the-click-that-opens-a-picker.md). 🔑drive the combobox by role; the dropdown AND NcDialog's Create/Cancel both teleport OUT of the testid div; `combo.fill()` hangs.

### A widget with `showTitle: false` has NO accessible label (2026-09-03)

🔴 **A CnDetailPage/CnDashboardPage widget whose LAYOUT entry says
`showTitle: false` renders neither its title text nor an `aria-labelledby`.**
`CnDetailPage.vue` binds
`:aria-labelledby="showGridTitle(item) ? \`widget-title-${item.id}\` : undefined"`,
so with the title suppressed the wrapper carries no label at all. There is no
`aria-label="<widget id>"` anywhere in nc-vue, and no `role="group"` on that
wrapper.

Two e2e selectors therefore MISS, and both were tried on dossiq #1713/#1722:

- `getByText('Core case data')` — the manifest `title` never reaches the DOM
- `[aria-label="case-core"]` — the widget id is never an aria-label

🔑 **Target what the widget's CONTENT renders.** `CnObjectDataWidget` emits
`aria-label="Click to edit {field.label}"` per editable field, so
`getByLabel('Click to edit Parent case')` asserts the same thing and survives.

🔑 The manifest tells you which it is: check the page's `config.layout` entry
for `showTitle`, not just the widget's `title`.

- 🔴🔥**AN UNSCOPED `.list-item` MATCHES NEXTCLOUD'S USER MENU**: attached-but-hidden, so `waitFor(attached)` passed and `click()` never became actionable → [list-item-menu](reference_an-unscoped-list-item-selector-matches-the-nextcloud-user-menu.md). 🔑"Target page has been closed" = the TEST timed out, not a crash.

- 🔴🔥**vue-select SPLITS AN OPTION LABEL INTO SPANS, so Playwright's accessible name never matches** → [vue-select-label](patterns.md). 🔑match on a substring locator, not the full name.

- 🔴**A CARD LINK'S ACCESSIBLE NAME IS THE WHOLE CARD** → [card-name](reference_a-card-links-accessible-name-is-the-whole-card.md). 🔑use `data-testid="cn-report-card"` or the `href`, plus a liveness control.

- 🔴🔥**FIX THE LOCATOR, NOT THE SPEC CI NAMED** → [fix-the-locator](reference_fix-the-locator-not-the-spec-that-failed.md). 🔑the named spec is often a victim of a shared locator, not the cause.

- 🔴🔥**A SKIP HUNTED A *TAB* THE MANIFEST DECLARES AS AN INLINE *WIDGET*** → [tab-is-a-widget](reference_a-skip-hunting-a-tab-that-is-really-a-widget.md). 🔑a skip count that DIFFERS between two runs of ONE commit is a broken predicate, not flake; `aria-label` REPLACES text for getByRole name.

- 🔴**A WIDGET INSIDE A `tabs` WIDGET HAS NO `aria-label`**: only top-level widgets get the manifest id, so 4 e2e failed on a tab that renders fine → [tab-child-no-label](reference_a-widget-inside-a-tab-has-no-aria-label.md). 🔑use the open `[role=tabpanel]`.

- 🔴🔥**AN ASSERTION INSIDE A *CLOSED* SIDEBAR CAN NEVER PASS** → [closed-container](reference_an-assertion-on-a-closed-container-can-never-pass.md).

Moved from MEMORY.md 2026-09-10 (size budget):

- 🔴🔥**A ZERO-SIZE BUTTON IS IN THE a11y TREE, SO `getByRole` MATCHES IT AND AN UNTIMED CLICK EATS THE WHOLE BUDGET** → [zero-size](reference_a-zero-size-button-in-the-a11y-tree-eats-the-whole-test-budget.md). 🔑READ `error-context.md` first; `display:none` does NOT reproduce it.

- 🔴🔥**`toContainText` READS HIDDEN NODES, `target="_blank"` NEVER NAVIGATES THE PAGE, AND A PANEL CAN HOLD A PANEL** → [three-e2e-traps](reference_playwright-reads-hidden-text-and-misses-a-new-tab.md). 🔑vue-select ships a hidden "Loading..." spinner in EVERY select.

- 🔴🔥**FOUR nc-vue LOCATOR TRAPS MADE 7 GREEN FEATURES LOOK BROKEN**: NcTextArea `inheritAttrs:false`, NcEllipsisedOption splitting a label, OCS GET without its header (412), pre-v7 toast markup → [ncvue-locators](reference_four-nc-vue-locator-traps-in-e2e.md).

### `getByRole('heading', {exact: true})` breaks on a heading that contains a link

`pages.spec.ts` looked for `heading {name: 'Configuration', exact: true}`. The page rendered `heading "Configuration External documentation" [level=2]`: a section with a `doc-url` renders that link **inside its own `<h2>`**, so the accessible name concatenates. The section, its description and its Save control were all present and correct.

🔑 The tell that it is not a regression: sibling sections without a `doc-url` (`Case Type Management`, `ZGW API Mapping`) pass the same assertion. **When one instance of a repeated pattern fails, ask what is different about that instance before suspecting the product.**

⚠️ Also recorded the same day: a grep of an npm package's installed tree returning **0** because it searched one file of a multi-file `dist`. `cn-index-page__empty` is in 9 files of `@conduction/nextcloud-vue` 2.49.0. **A zero from a wrongly scoped search is indistinguishable from a genuine absence** — search the whole dist.

## Routes, navigation and auth

- 🔴🔥**I DISPROVED A CORRECT HYPOTHESIS USING TESTS THAT COULD NOT FAIL** → [hash-in-history-spa](reference_a-hash-url-in-a-history-mode-spa-lands-on-the-index.md).

- 🔴🔥**NEXTCLOUD SERVES ITS LOGIN PAGE WITH HTTP 200**: basic auth does not authenticate a NAVIGATION, so a status assertion passes on the login screen → [nc-login-200](reference_nextcloud-serves-its-login-page-with-http-200.md).

- 🔴🔥**`page.route` MATCHES NEWEST FIRST**: a catch-all registered last ate the schema fetch; the dialog opened, rendered its buttons, and had ZERO fields → [route-order](reference_playwright-matches-routes-newest-first.md). 🔑broadest first; and my spec passed on **zero** POSTs because it never submitted.

- 🔴🔥**`.catch(() => {})` AROUND A FAIL-FAST NAV HELPER RAN 3 SPECS ON THE DASHBOARD, GREEN** → [catch-hides-rename](reference_a-catch-around-a-fail-fast-helper-hides-a-renamed-label.md). 🔑count call sites CHANGED vs FAILED; give the helper a RegExp.

- 🔴🔥**`page.goto()` DEFAULTS TO `waitUntil:'load'`, WHICH NEXTCLOUD NEVER REACHES** (notification poll) → [goto-load](reference_page-goto-defaults-to-load-which-nextcloud-never-reaches.md). 🔑reads as a broken ROUTE; use `domcontentloaded` + assert the MOUNT.

- 🔴🔥**PLAYWRIGHT's `request.newContext()` INHERITS `use.storageState`** (412 not 401) and withholds `httpCredentials` without a WWW-Authenticate → [pw-request-auth](reference_a-playwright-request-context-inherits-the-admin-session.md). 🔑`send:'always'`; test authz with GET, CSRF beats the guard on POST.

- 🔴🔥**A PLAYWRIGHT WRITE MADE IN THE PAGE IS NOT VISIBLE TO A READ VIA `page.request`** (CI only) → [ctx-write-read](reference_a-ci-only-appconfig-read-returned-empty.md). 🔑verify a write in the CONTEXT THAT MADE IT; reload+read the UI. Cleanup that must survive a failure goes in `afterEach`, not the test body. 4 specs → 1.

### A Playwright route glob that matches NOTHING runs the test against real data (2026-09-12)

`case-types-tabs.spec.ts` fulfilled `**/apps/openregister/api/objects/*/caseType*` to fake an empty list. The page actually requests `/apps/openregister/api/objects/18/128?_limit=100&_facets=extend`, because **OpenRegister addresses objects by numeric register and schema id**. A Playwright `*` does not cross `/`, so the pattern required a path segment *beginning* `caseType` and matched nothing at all.

🔑 **An unmatched route is silent.** The fixture does not error; the request simply goes to the real backend, and the assertion then fails against 28 genuine rows. The page snapshot showed no loader, no empty state of either kind, and real data: **the list was never emptied.**

⚠️ The near-miss that makes the pattern look right: `caseType` DOES appear in those URLs, but as a **query parameter** on the *statusType* requests. So grepping the network log for the token finds it and confirms nothing.

🔑 **Assert the precondition BEFORE the thing it guards.** That spec already had an `emptied` counter whose message named the problem exactly, but it was asserted **last**, so the missing empty state failed first and blamed the component for a precondition that had never been established. A precondition asserted after its dependents turns a fixture bug into a phantom product bug.

## Timing, budgets and retries

- 🔴🔥**`expect(await locator.count())` CANNOT RETRY** → [count-snapshot](reference_a-count-snapshot-is-not-a-retrying-assertion.md).

- 🔴🔥**A BUILD RUNNING DURING AN E2E FAKES FAILURES**: larpinq flipped FAIL→ok on load alone → [builds-during-e2e](reference_running-builds-during-e2e-fakes-failures.md). 🔑re-run clean before believing any FAIL.

- 🔴**AN INNER `expect` TIMEOUT == THE TEST BUDGET NEVER FIRES**: bare timeout, no assertion, reads as flake → [inner-timeout](reference_an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire.md).

- 🔴🔥**`locator.count()` IS A ONE-SHOT READ AND DOES NOT RETRY**, unlike `expect(locator).toHaveCount()`. shillinq's `assertIndexSurface` counted 900ms after navigation and reported `tables=0` **573ms before the response arrived**; the failure screenshot beside it showed the table painted with 12 rows. 🔑the tell is an artifact that contradicts the message. Wait for the surface to ATTACH before counting, and on failure report the slowest in-flight request by name. A flat `waitForTimeout(n)` plus a non-retrying read is the whole trap (shillinq#1580, the 2.5s audit-trails query is shillinq#1582).

- 🔴🔥**6 WORKERS ON ONE `php -S` MAKE A PAGE LOAD COST 13-23s**: a 60s budget holds about TWO loads, and `openApp()` before a deep link throws one away → [load-budget](reference_six-playwright-workers-on-one-php-server-make-a-page-load-cost-20s.md). 🔑a bare `Test timeout` names nothing: put an explicit timeout on every `goto`.

## Seeds, fixtures and residue

- 🔴🔥**AN E2E FIXTURE THAT CANNOT CLEAN UP BREAKS ITS NEIGHBOURS**: dossiq's `case` is ARCHIVAL so DELETE 403s; deleting the caseType it created left dangling refs and **15 unrelated specs** went red (dev was 145/146) → [fixture-orphans](reference_an-e2e-fixture-that-cannot-clean-up-breaks-its-neighbours.md). 🔑`ensureCaseType()` REUSES one; run the NEIGHBOURS, not just your spec.

- 🔴🔥**DELETING THE caseType YOUR FIXTURE CREATED 404s AN UNRELATED SPEC**: `ui-pages` went red on 'dashboard mounts without console errors', naming no URL → [fixture-casetype-404](reference_deleting-a-fixtures-case-type-404s-an-unrelated-spec.md). 🔑same-sha-twice FIRST, then read the URL out of the TRACE zip in python (`0-trace.network`), not the log. Delete what you FILED, keep what you DECLARED.

- 🔴🔥**A SEEDED ROW OFF THE END OF A BOUNDED LIST READS AS A BROKEN FEATURE** (3 specs, 1 cause; demo data, not residue) → [seed-off-the-end](reference_a-spec-that-seeds-a-row-into-a-bounded-shared-list.md). 🔑the sibling test that PASSES does so by NARROWING.

- 🔴🔥**E2E ROWS LAND ON A REAL PERSON'S TIMESHEET**: 4 runs left 10 h on admin's real September total, the spec calling them harmless → [e2e-residue](reference_e2e-residue-lands-on-a-real-persons-timesheet.md). 🔑ask what AGGREGATES a row; archival cases CAN be purged via occ; a throw in `expect.poll` ends it.

## Assert content, not presence

### 🔑 ASSERT CONTENT, NOT PRESENCE: IT IS WHAT CATCHES A WIDGET THAT MOUNTS AND NEVER FILLS

2026-09-09, dossiq. On one change, **local green preceded a real defect twice**,
and both times the only thing that caught it was an assertion about **content**
rather than presence.

- A folded tab section rendered its **heading over an empty host**. A sibling test
  asserting the wrapper was visible passed happily; `not.toBeEmpty()` on the host
  is what failed.
- The first fix measured inside a `:ref` callback, which runs *during* the patch,
  so the reactive write was dropped and every heading stayed hidden. Two
  previously-passing tests went red **on the change meant to fix one of them**.

🔑 `toBeVisible()` on a container is nearly free of information: a wrapper renders
whether or not its child resolved. The question worth asking is whether anything
is *inside* it.

⚠️ **But the inverse then bites.** Once a correctly-empty section collapses to zero
height, `toBeVisible` FAILS on it for exactly the reason the component is right.
Such sections must be asserted `toBeAttached`; keep visibility only where it is a
claim rather than a measurement of CSS. Ordering tests must move off bounding
boxes onto DOM order for the same reason: comparing boxes asserts both have
height, which is not the claim.

🔑 **Read both halves in ONE polled `evaluate`.** Comparing a snapshot of the
heading against a retrying matcher on the host measures them at different
moments, and the invariant is about a single moment.

⚠️ Widgets here mount empty and fill after their own fetch, so a single check on
mount records every section as empty. And gating the mount on having content
deadlocks: a widget that never mounts can never fetch what would let it render.

- 🔴**`toHaveCount(N)` AS A NO-LOSS GUARD REDS ON *ADDING***, passes on a swap, names nothing → [count-cannot-name](reference_a-count-assertion-cannot-name-what-went-missing.md). 🔑match the card-text PREFIX.

The index hit its size budget. These entries are verbatim what it used to say; the linked reference file is always the fuller account.

- 🔴🔥**AN E2E ASSERTING ENGLISH LABELS FAILS ON A DUTCH INSTANCE**: 5 of 7 red on a CORRECT nav → [e2e-english-only](reference_an-e2e-that-asserts-english-fails-on-a-dutch-instance.md). 🔑CI is English; assert ids, and check `occ user:setting admin core lang` first.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (59)

- [[a-card-links-accessible-name-is-the-whole-card]]: CnReportsPage wraps title, description and category in one anchor, so getByRole('link', {name: label, exact: true}) matches nothing
- [[a-catch-around-a-fail-fast-helper-hides-a-renamed-label]]: navTo throws BY NAME when a sidebar label is gone; three specs wrapped it in .catch(() => {}) and ran against the Dashboard instead, green, for as long as the rename stood.
- [[a-ci-only-appconfig-read-returned-empty]]: On versioniq CI, a write made in the Playwright page is not visible to a read made through page.request; four e2e specs turned on it
- [[a-count-assertion-cannot-name-what-went-missing]]: toHaveCount(N) as a no-loss guard reds on ADDING an item, passes on a swap, and never says which item vanished
- [[a-count-snapshot-is-not-a-retrying-assertion]]: expect(await locator.count()) takes one snapshot and cannot retry, so it measures the pre-fetch DOM — I replaced a positional flake with this and produced a new flake
- [[a-data-cn-field-wrapper-swallows-the-click-that-opens-a-picker]]: Clicking `[data-cn-field=\"x\"]` in a CnFormDialog e2e never opens the NcSelect inside it, so the run fails 20s later on a missing option instead of at the missed click
- [[a-data-testid-lands-on-the-components-root-not-its-button]]: A data-testid on a wrapper component falls through to its ROOT element, not the inner interactive one — el.click() on NcActionButton's <li> is a silent no-op and the spec fails four lines downstream.
- [[a-function-does-not-survive-page-evaluate]]: A function inside an object returned from Playwright page.evaluate is lost crossing into Node, so a typeof x.mount check in Node can never pass; compute typeof inside the page
- [[a-hash-url-in-a-history-mode-spa-lands-on-the-index]]: 43 e2e navigations across 19 learniq specs used #/… against a createWebHistory router, so every one rendered the Dashboard — and the tests that \"passed\" were the ones asserting nothing
- [[a-new-tab-strip-steals-every-getbyrole-tab-lookup]]: Adding a tabs widget to a page body gave six labels a second owner; existing specs using getByRole('tab', …).first() silently switched to driving the new strip instead of the sidebar.
- [[a-parallel-login-as-the-film-user-ends-the-takes-session]]: Other lanes signing in as pieter on :8076 while a demo-film take records can end the recorder's Nextcloud session mid-scene, so the take films the login page; RUN.lock does not prevent it (24 Nov 2026).
- [[a-playwright-request-context-inherits-the-admin-session]]: testing admin-gating in Playwright against Nextcloud needs an explicit empty storageState and httpCredentials send always, or both the anonymous and the non-admin leg silently test the wrong caller
- [[a-relative-day-assertion-in-an-e2e-test-breaks-after-midnight]]: A Playwright test that asserts a relative age such as 'Verouderd 24 dagen' against seeded dates goes red when the run crosses midnight; freeze the clock in the test.
- [[a-seed-that-writes-one-key-of-two-reopens-the-wizard]]: buildiq's CI seed set demo_data_decided and not demo_dataset, so the setup wizard masked every click and 36 specs across 7 files failed on locator.click timeout
- [[a-shared-playwright-browser-cache-can-lose-the-browser-a-repo-pins]]: The shared ~/.cache/ms-playwright on the box can lose the browser build a repo's Playwright pins when another session installs a newer Playwright, so that repo's e2e fails with 'executable doesn't exist'; use a private PLAYWRIGHT_BROWSERS_PATH and never touch the shared cache.
- [[a-skip-hunting-a-tab-that-is-really-a-widget]]: 16 decidiq e2e tests across 6 files skipped permanently blaming deploy drift, because they clicked sidebar tabs that the manifest declares as inline widgets; three detail pages ship exactly one real tab (History)
- [[a-spec-that-seeds-a-row-into-a-bounded-shared-list]]: three dossiq e2e specs failed as \"the feature does not show my row\" when the row was simply off the end of a paginated or limited list already full of demo data
- [[a-widget-inside-a-tab-has-no-aria-label]]: CnDetailPage sets aria-label to the manifest widget id only on top-level widgets, so `[aria-label="<id>"]` never matches a widget rendered as a child of the tabs widget
- [[a-zero-size-button-in-the-a11y-tree-eats-the-whole-test-budget]]: getByRole matches zero-size elements, so .first() can pick an unclickable one; an untimed click then waits out the whole test budget and the error surfaces from the NEXT call as "Target page, context or browser has been closed". Diagnosed on integriq flows-editor.spec.ts:153, red for days.
- [[an-assertion-on-a-closed-container-can-never-pass]]: a Playwright assertion on an element inside a collapsed sidebar fails identically to the feature being broken, so widening the assertion or fixing the feature both look like they did not work
- [[an-e2e-fixture-that-cannot-clean-up-breaks-its-neighbours]]: dossiq's `case` schema is ARCHIVAL, so DELETE answers 403 — a fixture that created a caseType and deleted it left cases with a dangling reference, and 15 unrelated specs went red
- [[an-e2e-that-asserts-english-fails-on-a-dutch-instance]]: A spec asserting English UI strings passes in CI and fails on any instance whose admin user language is nl, and the failure reads as a broken feature.
- [[an-inner-expect-timeout-equal-to-the-test-budget-can-never-fire]]: A Playwright `expect(...).toBeVisible({timeout: 90_000})` inside a test whose own timeout is also 90s reports a bare \"Test timeout exceeded\" with NO failing assertion, which reads as flake.
- [[an-unscoped-list-item-selector-matches-the-nextcloud-user-menu]]: `.list-item` unscoped matches Nextcloud's global header user-menu entries, which are attached but never visible, so waitFor(attached) passes on the wrong element and the click can never become actionable
- [[cnapproot-mounts-a-support-dialog-that-masks-every-click]]: CnAppRoot mounts CnSupportDialog on first open by default, and its modal mask eats every click; adopting the shell cost launchpad 62 of 147 specs
- [[compdiff-networkidle-wait-ate-232-seconds-per-board]]: The COMPDIFF measuring tool waited for networkidle with a 240 s timeout and Nextcloud never goes idle, so each board cost 4 to 5 minutes; waiting for load, no in-flight requests and a still layout cut it to under 1 minute.
- [[default-playwright-workers-oversubscribe-this-box]]: conduction-website's full Playwright suite went red with DIFFERENT tests each run under the local default worker count, all green in isolation; at --workers=2, CI's count, it was 273/273. WebKit cannot launch locally at all.
- [[deleting-a-fixtures-case-type-404s-an-unrelated-spec]]: An e2e afterAll that deletes the caseType it created leaves dangling references; the failure lands in an UNRELATED spec asserting the dashboard mounts without console errors
- [[e2e-against-a-build-that-ships-the-traffic-client-posts-real-page-views]]: conduction-website's deploy workflow builds with PORTALIQ_TRAFFIC_ORIGIN set and then runs Playwright against that build, so every page a test loaded posted a real page_view to the production portaliq collector: 46 of the first 58 stored events came from localhost:4173.
- [[e2e-residue-lands-on-a-real-persons-timesheet]]: A spec that books hours as admin leaves them on admin's real timesheet; \"harmless leftover rows\" was false, and a throw inside expect.poll ends the poll
- [[e2e-suites-that-never-run-in-ci-rot-silently]]: thematiq's Playwright job is SKIPPED on push to development, so its 508-test suite rotted (about 2/3 red on the first live run, 24 Nov 2026): restricted token sets 403 without a licence confirmation, admin panels hidden behind #hash, a CSS check missing core's paint. launchpad's suite is 2,421 tests, about 13 h serial on :8076.
- [[fix-the-locator-not-the-spec-that-failed]]: A bad selector is usually copied across several spec files; fixing only the one CI named leaves the rest red and makes the fix look ineffective.
- [[four-nc-vue-locator-traps-in-e2e]]: Four Nextcloud-component locator traps that make a correct feature look broken in Playwright: NcTextArea's inheritAttrs, NcEllipsisedOption splitting a label, the OCS CSRF header, and pre-v7 toast markup
- [[local-e2e-failures-were-my-own-throttle]]: Repeated local e2e runs trip Nextcloud's brute-force throttle (429) and the failures read as product debt — reset the throttle for the HOST's IP before believing any local red
- [[nc-vue-e2e-harness-scenario-names-must-not-contain-app-vue-keywords]]: nextcloud-vue's e2e/harness/App.vue picks a harness with `search.includes('dash')` style checks, so a scenario named dash... or ...canvas... opens the wrong harness and the e2e fails for the wrong reason.
- [[nextcloud-first-run-wizard-eats-e2e-keystrokes]]: Nextcloud's firstrunwizard renders a full-screen modal on every FRESH instance and swallows clicks and keystrokes, failing Playwright specs with symptoms that never name it
- [[nextcloud-serves-its-login-page-with-http-200]]: Nextcloud answers /login with 200 and basic auth does not authenticate a browser navigation, so a status-code assertion passes while sitting on the login screen
- [[overlay-breaks-only-clicks-not-visibility]]: An overlay that doesn't hide content breaks only CLICKS — every visibility assertion still passes, so it presents as a mystery timeout on a visibly-fine control.
- [[page-evaluate-before-goto-runs-on-about-blank]]: A Playwright helper that runs page.evaluate(fetch('/index.php/...')) before any page.goto runs on about:blank, where a relative URL has no origin, and the error reads like a bad path
- [[page-goto-defaults-to-load-which-nextcloud-never-reaches]]: Playwright's page.goto defaults to waitUntil load, and Nextcloud's notification poll keeps the network busy, so the wait cannot finish and reads as a broken route
- [[password-confirmation-expires-so-a-provisioning-spec-breaks-by-sort-order]]: Nextcloud expires password confirmation 30 minutes after login, so a Playwright spec that provisions accounts through the shared admin session fails purely because of where it sorts in the run
- [[php-session-gc-shorter-than-nextcloud-session-signs-users-out]]: A Nextcloud container with PHP session.gc_maxlifetime 1440 (the php default) signs users out mid-session when other traffic triggers session GC; set it to 86400 to match Nextcloud's session_lifetime (demo film, 24 Nov 2026).
- [[pixel-shots-must-wait-for-data-not-a-fixed-three-seconds]]: Under build load the :8080 reads take 3 to 10 seconds, so a board measurement shot 3 seconds after load captures spinners and scores a working page as broken; settle 12 seconds or until real data is on the page.
- [[playwright-in-a-git-worktree-with-symlinked-node-modules-needs-a-long-timeout]]: nc-vue Playwright specs fail on the default timeout inside a git worktree whose node_modules is a symlink, because vite serves the icons one by one; run with --timeout=240000 --workers=1 and confirm with a control run.
- [[playwright-matches-routes-newest-first]]: page.route handlers are checked NEWEST FIRST, so a catch-all registered last swallows every specific route above it; the harness dialog opened and rendered with no fields
- [[playwright-reads-hidden-text-and-misses-a-new-tab]]: Three e2e traps measured live: toContainText reads hidden nodes (vue-select's spinner), target=_blank means the page never navigates, and a panel can contain another role=tabpanel.
- [[playwright-recordvideo-starts-at-the-first-painted-frame]]: Playwright recordVideo starts at the page's first painted frame (its first navigation), not at newPage, so times measured from page creation run seconds ahead of the video.
- [[portaliq-serves-one-stored-page-per-audience-so-e2e-seeds-collide]]: portaliq's provider serves ONE active portalPage row per audience (sorted by id, first wins, warning 'multiple active portalPage objects'), so an earlier e2e run's leftover row replaced the running spec's own page; isolate each spec on its own audience
- [[route-abort-logs-a-console-error-that-reddens-no-error-tests]]: Playwright `route.abort()` makes the browser log `Failed to load resource: net::ERR_FAILED`, so a spec asserting no console errors fails; conduction-website development went red until the analytics stub used `route.fulfill({status: 204})`.
- [[running-builds-during-e2e-fakes-failures]]: npm ci/build running concurrently with a Playwright e2e starves the instance and produces FAIL verdicts for apps that are fine
- [[setup-wizard-modal-blocks-every-e2e-test]]: CnAppRoot auto-opens the setup wizard as a modal-mask whenever an OPTIONAL setup step is unmet; fresh Playwright contexts never carry the dismissal flag, so it covers the app in EVERY test — and it reads as \"the sidebar is broken\
- [[setup-wizard-replaces-the-shell]]: A first-run setup wizard renders INSTEAD of the app shell, so every UI e2e spec times out on a nav selector while API specs pass — and the flag you reach for is not the one the code reads.
- [[six-playwright-workers-on-one-php-server-make-a-page-load-cost-20s]]: CI runs Playwright with 6 workers against a single-threaded `php -S`, so one page load costs 13-23s against a 60s budget — a spec has room for about TWO loads, and an abandoned `openApp()` before a deep link is most of the budget spent on a page nothing asserts.
- [[the-setup-wizard-mask-re-arms-on-every-version-bump]]: CnSetupWizard's dismissal key contains the manifest setup.version, so a suite green for weeks goes red the moment the app is upgraded.
- [[the-setup-wizard-modal-mask-fails-e2e-suites-wholesale]]: An unmet setup step opens CnSetupWizard, whose modal mask intercepts every click, so a whole E2E suite fails as click timeouts; fix the seed, never try to dismiss it.
- [[the-shared-browser-caches-app-js-across-renders]]: The shared playwright-mcp browser keeps its HTTP cache across sessions; clearCookies does not clear it, so a render after an app rebuild can show the OLD JS and make merged fixes look missing; render in a fresh browser.newContext()
- [[two-playwright-runs-sharing-one-output-folder-fail-each-other]]: Two Playwright runs pointed at the same --output folder wipe each other's traces; tests then fail with ENOENT in afterAll, not on an assertion, and read as real reds.
- [[visual-helper-shootbynav-header-nav-bug]]: GAP-5 _visual-helpers.ts shootByNav matches NC's top header app-menu (first <nav>) instead of the app sidebar → silently shoots the app root; fixed in petstore, fleet copies still broken
- [[vue-select-splits-a-label-so-getbyrole-name-never-matches]]: vue-select renders an option label as adjacent spans; Playwright's accessible-name computation joins them with a SPACE, so getByRole('option', {name}) never matches while the option is plainly on screen

<!-- MEMBERS:END -->
