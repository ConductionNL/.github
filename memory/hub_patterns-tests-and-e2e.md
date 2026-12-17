---
name: hub_patterns-tests-and-e2e
description: "Test and e2e harness traps: Playwright, Newman, mocks, assertions that cannot fail, CI-only failures, live verification"
metadata:
  type: reference
  node_type: hub
  hub: patterns
  visibility: public
---

# Patterns: tests and e2e harnesses

**Belongs here:** how a test, mock, e2e spec or live-verification run lied, passed over a defect, or blamed the wrong layer.

**Not here:** gate and lint mechanics → [[hub_patterns-ci-gates-and-tooling]]; product behaviour of OpenRegister, manifests and widgets → [[hub_patterns-openregister-and-ui]]; general reasoning and research lessons → [[hub_patterns-research-and-reasoning]]

## Playwright harness traps

### 🔥🔥🔥 Playwright `use.storageState` IS INHERITED by contexts created INSIDE a test (2026-08-10)

The root config's `use.storageState` — the admin session harvested by
`global-setup.ts` — **is inherited by `request.newContext(...)` and
`browser.newContext(...)` created inside a test**. So a context built for another
user still carries admin's cookies, and **Nextcloud prefers the session over the
`Authorization` header**. The tell was in the failure text both times:
`"createdBy":"admin"` on a share the grantee had just been refused.

🔑🔥 **The worst case was a test that PASSED**: `ci/public-share.spec.ts`'s
"anonymous visitor" was **a logged-in administrator**, and every assertion still
held — because token gating does not depend on who the caller is. **A green test
whose premise is false.** ✅ Sweep rule: every `newContext` under `tests/e2e/`
must either genuinely want the admin session or say
**`storageState: undefined`** — which `tests/e2e/fixtures/secondary-user.ts`
already documents as *"load-bearing"* for `browser.newContext()`. The **API**
variant had never been hit because **no cross-user API spec had ever run in CI**.

🔑 **Widening the CI scope did not break these specs — it exposed them.** They
had only ever run under a config with **no `storageState` at all**.

⚠️ Related, same session: `page.request` authenticates by session but **without
Nextcloud's `requesttoken`**, so `GET /api/admin/settings` answered NOT OK — and
the spec read that failure as *"personal dashboards are enabled"*. **A newly
added assertion ("an unreadable response used to be read as enabled") is what
turned that silent default into a named failure** and produced the diagnosis.

### 🔥🔥🔥 "UNAUTHENTICATED" PROBES THAT ARE LOGGED IN — two tools, same trap (2026-08-10)

- **Newman**: `auth: {type: noauth}` removes the **Authorization header** but **NOT
  the session cookie**. Five openbuild probes labelled "unauthenticated" were
  logged-in requests. Measured: **9 headers / 576 B vs 8 / 285 B**, one origin
  apart. ⚠️ `pm.cookies.jar().clear()` is **not** the fix — it reports success
  over an empty view while the Cookie header is still sent.
- **Playwright**: root `use.storageState` is inherited by contexts created inside
  a test, so a `newContext` for another user carries admin's cookies and NC
  prefers the session over `Authorization`. One "anonymous visitor" test was a
  logged-in admin **and stayed green**.

🔑 **Any test asserting an anonymous/other-user path must PROVE the identity it
sent**, not merely omit a header.

### 🔥🔥 Playwright `page.request.get()` sends COOKIES but NOT `requesttoken` → framework 412

pipelinq, 2026-08-11. Four e2e tests failed with **412 Precondition Failed**.
Cause: `page.request.*` shares the browser's cookie jar **but not the
`requesttoken` header**. A controller carrying `#[NoAdminRequired]` **without**
`#[NoCSRFRequired]` therefore trips Nextcloud's `SecurityMiddleware` CSRF check,
which raises **before the controller body runs**.

🔑🔥 The tell that misleads: `grep STATUS_PRECONDITION_FAILED lib/` returns
**nothing** — the 412 is emitted by the **framework**, not the app. So a test
expecting 400 gets 412 and the app looks wrong when the harness is.
🔑 **Fix in the TEST**: `page.evaluate(fetch …)` with the `requesttoken` header,
which is what the passing tests in the same suite already do.
🔴 **Explicitly rejected: adding `#[NoCSRFRequired]` to a controller to make a
test pass.** That weakens production CSRF protection to satisfy a harness gap —
the exact "never make a gate green by weakening it" failure, one layer down.

### 🔥🔥🔥 A SERVICE WORKER CAN SWALLOW `page.route()` — and ours could only break requests, never serve them (2026-08-10, procest#780)

**A worker-claimed request never reaches Playwright's `page.route()`** → `net::ERR_FAILED`
and **zero `Route.fulfill` entries in the trace**. Two stacked defects:

1. `public/service-worker.js` decided *"is this a map tile?"* with a **substring**
   test over `url.host + url.pathname`:
   `/(brtachtergrondkaart|wmts|pdok|service\.pdok\.nl)/i`. Since
   `migrate-pdok-to-openconnector` the app's **own** lookups live at
   `/apps/openconnector/api/pdok/*` — so they matched on the literal `pdok` and
   were claimed. ✅ Fix: an **exact third-party host allow-list**; same-origin is
   never a tile.
2. 🔴 **A Service Worker inherits the CSP of its OWN script response.**
   `DashboardController::serviceWorker()` shipped NC's default
   `default-src 'none'` with **no `connect-src`**, so *every* `fetch()` the
   worker made was blocked — **it could only break a request, never serve one,
   and the offline cache could never be populated at all.** ✅ Fix:
   `connect-src 'self' https://service.pdok.nl` on the script response.

🔑🔥 **Why it was CI-only**: the worker's scope is `generateUrl('/apps/procest/')`,
which keeps the `/index.php` prefix **unless `front_controller_active` is set**.
On CI (`php -S`) the spec's URL is *inside* the scope; on the docker images
everyone develops against it is *outside*, so the worker is invisible locally.
⚠️ **Do NOT "fix" this with `serviceWorkers: 'block'`** — that hides the defect.
Navigate into the scope and await `navigator.serviceWorker.controller`.

⚠️ Two more from the same file: the spec resolved
`NEXTCLOUD_URL || 'http://localhost:8080'` — **the shared dev container** — and
seeded/deleted OpenRegister objects there. And `addressesRegisterAvailable()`
returned `status() !== 404`, so a **401 read as "installed"**.

✅ **A fourth test written in that pass went GREEN under the planted defect and
was REMOVED** rather than kept as a check that cannot fail.

⚠️ **Corrections to claims I had relayed about procest's #719 stall**: there are
**no "~14 `registerObjectType()` round-trips"** to batch — they are synchronous
in-memory seeds and `initializeStores()` makes **exactly one** network call; and
the `fetchSettings()` de-dup theory is **unconfirmed** (0 duplicate
`/api/settings` calls out of 86). The stall **moves between spec files on one
SHA**, so it is the shared bootstrap, not any spec.

### 🔥🔥 `waitForLoadState('networkidle')` HIDES the race it appears to fix

openbuild gate-58, 2026-08-11: 14 live sites cleared, `[gate-58] PASS` in real
CI, suite time **29.6m → 19.8m**.

🔑🔥 Four sites clicked Save and then "waited" with `networkidle` — **which does
not wait for the save XHR at all.** `SchemaDesigner.save()`'s own comment records
that its writes used to 404 silently, and **under `networkidle` a 404 and a
success are indistinguishable.** Fix: arm `waitForResponse()` on the write
*before* the click and assert 2xx.

Other shapes found behind the same wait:
- A leak assertion reading `innerText().catch(() => '')` — an unrendered page
  yields `''`, which **passes trivially**.
- A "wizard is absent" check that **passes on a blank page**; fixed by running
  the positive control (designer rendered) first.

⚠️ **A real product bug was hiding behind a 60s `networkidle`:** the application
detail page **re-mounts its sidebar after first paint and discards an
already-selected tab**. A user clicking "Version history" early sees the same
undo. The long wait was buying time for the re-mount, not for the network.

🔑 Same-commit-different-result is proof the commit does not determine it: the
dispatch run gave 181/2 and the PR run 180/3 on `88d6afa`, the extra failure in a
file the branch never touched and already failing on `development`. **A flake,
named and evidenced rather than absorbed** — with the honest caveat that removing
~10 minutes of dead waiting may expose it more often without causing it.

### 🔴🔥🔥🔥 A 41 MB DOM makes Playwright ROLE queries never return — read as "flaky"

procest #784, settled from the trace:
```
DONE      3.5s   page.goto('/settings/admin/procest')
DONE     22.5s   expect(heading "Case Type Management")  ← 15s timeout, took 22.5s, PASSED
NEVER-RETURNED   expect(button /Add (Item|Case Type)/)   ← 10s timeout, never returned
```
**The page loads in 3.5 s.** The largest frame snapshot is **41,214,045 bytes —
~41 MB of DOM**. Playwright's `getByRole` must compute the **accessibility
tree**; at that size the first query limps in at 22.5 s (past its own 15 s cap)
and the second never finishes.

🔑🔥 The two anomalies that made no sense are explained by it: `Received:
undefined` instead of `false` (**the assertion never resolved**), and
`error-context.md` carrying **no ARIA snapshot at all** — only 13 screencast
frames across a 300-second test.
🔑🔥 **The "flakiness" was timing noise sitting on top of a page orders of
magnitude too heavy, and every re-roll stepped straight past it.** Three
successive diagnoses were wrong (post-failure artifact capture; a test on its own
timeout boundary; an unrelated PR's fault) before the trace settled it.
✅ Fix order recorded: find why 14 sections produce 41 MB → lazy-render → **scope
the queries to a container (same element, same role, same name — not asserting
less)**. Explicitly **not** raising the cap.

### A Playwright assertion chained onto a Promise: throws, and asserted nothing anyway (2026-09-01)

🔴🔥 **`expect(x).toBeVisible()` resolves a PROMISE.** Chaining `.locator()`,
`.waitForRequest()` or `.first()` onto it is a `TypeError` at runtime, and the test
dies before it asserts anything. Found in THREE apps in one sweep:

| app | chain | error |
|---|---|---|
| larpinq | `dialog.waitFor(…).catch(…).locator(…)` | `.locator is not a function` |
| learniq | `expect(btn).toBeVisible().waitForRequest(…)` | `.waitForRequest is not a function` |
| buildiq | `expect(page).toHaveTitle(…).locator(…)` | `.locator is not a function` |

🔑 **The locators they build are also DISCARDED**, so even with the chain repaired
they assert nothing. Every one carried a name promising a real check: *"character
form requires name field"* asserted no field, *"template gallery route renders"*
asserted no gallery. Fixing the TypeError is half the job; the other half is
deciding what the test was supposed to prove.

⚠️ `waitForRequest` is a **Page** method, and the waiter must be armed BEFORE the
click. A request started by the click cannot be caught by a waiter created after it.
learniq's own file had the correct idiom twenty lines above the broken one.

🔑 Find them all with:
```
python3 - <<'PY'
import re, glob
pat = re.compile(r'\.(toBeVisible|toHaveTitle|toHaveURL|toHaveText|waitFor)\([^)]*\)\s*\n\s*(//[^\n]*\n\s*)*\.(locator|waitForRequest|first|click)\(', re.M)
for f in glob.glob('tests/e2e/**/*.ts', recursive=True):
    s=open(f).read()
    for m in pat.finditer(s): print(f, s[:m.start()].count(chr(10))+1, m.group(1), '->', m.group(3))
PY
```

### 🔑🔥🔥🔥 `mode: 'serial'` — a test that "passed" NEVER RAN

pipelinq. A brief cited a sibling test passing as counter-evidence. **It is not
evidence**: that describe block is `mode: 'serial'`, so when the earlier test
failed **the two after it never executed** — and Playwright does not report them
as failures.
🔑🔥 **In a serial block, "not failed" ≠ "passed".** Check execution, not the
absence of red. Same family as `pm.test.skip` and gate NOT-APPLICABLE.

## Assertions that cannot fail or blame the wrong layer

### 🔥🔥 A HANDLER FOR AN EVENT THAT CAN NO LONGER FIRE

gate-34 work replaced all seven `window.confirm`/`prompt` calls with real
dialogs. Two specs still drove those flows with
`page.once('dialog', d => d.accept())`. **Playwright reports NOTHING for a
handler that never runs** — so the click opened the Vue dialog, nobody
confirmed, and the delete never happened.
🔑🔥 **It only went red by luck**: both specs happen to assert the row
*disappears*. One asserting *"the list is unchanged"*, or checking a toast,
would have gone **green over a click that did nothing.**

⚠️ Also found: a spec whose own comment admitted its fixture was *"created via
the wizard's dev-prod preset during this session's live-verification"* —
**nothing in CI created it**. And six assertions demanding a snapshot listener
that **ADR-002 retired and the spec forbids** — they could only pass **if the
product regressed**.

⚠️ **gate-49 blind spot**: it flags lookups **outside** a try/catch only, so the
8th instance of "`resolveVersionBlob()` promises null while `find()` throws"
(404 → 500) was missed by the sweep that fixed the other seven.

### 🔥🔥 `page.once('dialog', …)` after a native dialog was replaced by a component

openbuild, 2026-08-11. A PR swapped seven `window.confirm` calls for a
`ConfirmActionDialog` component. Two specs still carried
`page.once('dialog', d => d.accept())`.

**That handler never fires against a page with no native dialog, and throws
nothing.** So the click opened the component dialog, nobody answered it, the
delete never ran — and the assertion failed *accusing the endpoint*. The test
pointed at the wrong layer entirely.

🔑 Fix shape: a helper that **asserts the dialog appeared** before answering it,
addressed by accessible name. 🔑 Control that proves it: **skips stayed at 68** —
the two reds became passes, not skips.

⚠️ Same session, same repo: `openbuild-rbac.postman_collection.json` confirmed
the Newman one-jar trap — collection-level Basic auth as admin, a Setup folder
running ten admin requests to seed the single per-host jar, then requests
overriding auth to viewer/editor/outsider while still carrying the admin cookie.
`pm.cookies` appears **0 times** in the file. 🔑🔥 The sharp point: the two
requests that PASS pass for the same reason — **that collection has never tested
RBAC in either direction.** See [[newman-cookie-jar-runs-as-whoever-authed-last]].

⚠️ **`enable-newman: false` and it has NEVER been true** in openbuild's workflow
history — so its "15 Newman failures, each with a stated reason" describes a
suite CI does not run; the figure exists only on an unmerged PR. **Check whether
the job runs before treating its numbers as fleet state.**

⚠️ doriath's non-coverage 0 rests on **60 `@spec exclude` + 53 `@e2e exclude`**
waivers the runner honours. A full-scope green there partly asserts that someone
justified those 113 — worth auditing before quoting it as clean.

### 🔥🔥🔥 "heading not visible" was TWO headings — a strict-mode violation, and a real WCAG defect

procest `avg-verwerkingenlogging.spec.ts:42`. The assertion said
`toBeVisible() failed` on `getByRole('heading', …)`. The **trace artifact's
`error-context.md`** carried the real error:
```
strict mode violation: ... resolved to 2 elements:
  1) <h2 class="modal-header__name">Data subject access export</h2>
  2) <h2 data-v-3de9aa6e="">Data subject access export</h2>
```
**Not a missing heading — two of them.** `NcModal`'s `name` prop already renders
the dialog heading *and* wires the accessible name; two modals rendered a
**second `<h2>` with the identical string** in the body. **Six of the eight
modals that set `name` do not** — these were outliers.
🔴 Genuine WCAG defect: a screen-reader user hears the dialog title **twice**.
🔑🔥 **Reading the assertion alone leads to "fix the literal" or "loosen the
selector" — both leave the defect in place.** Read the trace, not the message.

🔑🔥🔥 **Why it framed an innocent PR**: the two headings mount at **different
moments** (header with the dialog, second with the body slot), so an assertion
resolving **early sees one and passes**, **late sees two and throws**.
**Deterministic within a run, nondeterministic across runs** — which is exactly
why it read as "4.3s twice, therefore causal" and made an unrelated PR look
guilty. **A stable timing does not prove a stable cause.**

✅ Fix guards **every** modal, not the two found — with a **non-empty-scope
assertion so it cannot pass vacuously**. Planted TP: restoring a duplicate gives
`1 failed | 11 passed`.

### 🔥🔥 A WRITE-ONLY field is invisible to a response-shape assertion

shillinq gate-57, 2026-08-11. `WidgetService::createAppointment` was deleted as
"redundant"; it was the **only** writer of `customerName`/`customerEmail`/
`customerPhone`, which the register declares on `Appointment`. The routed twin
wrote only an anonymised `customerId`.

🔑🔥 **A 4000-test suite never saw it because every test asserted the RETURNED
payload.** Those fields are write-only by design, so a response-shape assertion
is *structurally incapable* of observing them. The fix is a test that asserts
the **saved** payload — proven by dropping the fields and watching it go red
(`Failed asserting that null is identical to 'Alice Smith'`).

⚠️ **The reviewer's own instruction ("collapse both onto the service") would have
caused a SECOND regression** — the service wrote `status: 'confirmed'` while
REQ-BCA-005 / REQ-BCF-010 require `pending_confirmation` for self-service, and
the ConfirmationToken, the confirmation email and the auto-cancel job all key off
it. The agent refused the literal instruction and built a **spec-determined
union** instead. 🔑 Neither implementation was wholesale correct.

🔑🔥 **The diagnosis to carry: ASYMMETRIC CHECKING.** It verified the service
added nothing the controller had and never checked the converse. **Two
implementations unequal in EITHER direction disqualifies "redundant".** It had
even filed the PII gap as a follow-up in the same PR without connecting it to its
own deletion — *the finding and the deletion sat six paragraphs apart in a
document it wrote.*

⚠️ Stopped correctly on a product call: the two name validators disagree
(controller accepts `"J.R. Smith"`; the spec-exact one rejects dots). Adopting
the stricter one **tightens a live public endpoint** — kept, tested and
documented as pending rather than quietly enforced.

### 🔑🔥🔥 A failing test tells you WHERE IT STOPPED, not what is wrong underneath

decidesk, 2026-08-11. An agent predicted a fix would take E2E 12 → 10, then
corrected to 12 → 11 — **and was still wrong twice**, both times because it read
the *shape* of a failure instead of its **error text**.

`crud-persistence:318`: the ordering fix **worked**, but the test now fails
**further along**. The proof is an **absence** — the base run's diagnostic
(`total=25 pages=2 returned=20 containsNeedle=false`, emitted *only* from the
catch around the list assertion) appears **nowhere** in the new log, so that
assertion passed. It now dies at `waitForSelector('[data-testid="app-root"]')` on
the new record's detail page: **a previously-masked defect the pagination bug was
hiding.**

🔑🔥 **Fixing the first failure in a chain reveals the second — a flip count
predicted from failure shape will be wrong.** Read this run's error text, and
treat a *missing* diagnostic line as positive evidence the earlier stage passed.

### 🔑🔥🔥🔥 THE CI DATA SURFACE IS NARROWER THAN THE SEED IMPLIES — fields mirror apps CI never installs

pipelinq #769, the last of 18 failures. The obvious diagnoses were **all wrong**:
`address` **is** on all 5 seeded clients **and** in the widget's include set — so
neither seed data nor manifest config explained it.

🔑🔥 **Every field in that Identity widget is a READ-ONLY MIRROR of a Nextcloud
Contact** (`vCard FN`, `EMAIL`, `TEL`, postal address, `URL`) — **and the CI
instance provisions no Contacts.** The widget has **no seed-owned field to assert
on at all**, so any further field swap inside it fails identically.

🔑🔥 **Generalisation: a test can be green or red by luck of which row a picker
returns, or by whether an ENTIRELY DIFFERENT APP is installed — and neither is
visible in the test.** Third instance on one branch, after the `winProbability`
gap and the segment `entityType` mapping.
✅ Honest routes given: assert on the sibling widget's **client-owned, universal**
fields, or assert the mirrored widget **structurally** and put the value
assertion where the seed actually controls it.
🔴 **Explicitly forbidden: retreating to "some field renders"** — that passes on a
widget showing nothing but labels.

📉 #769 trajectory: **18 → 5 → 1 failures.** Each round the remaining failures
were fewer *and* better understood, because each was traced to a cause rather
than patched.

#### ⚠️🔴 CORRECTION to the entry immediately above — the mirror theory was WRONG

**Refuted by the run's own evidence, which was available when I recorded it:**
`Name`, `Email` and `Phone` **rendered in the same assertion loop**; only
`Address` did not. **Unpopulated Contact mirrors would have taken all four down
together.** And `address` is present on **5 of 5** demo-seeded clients
(re-checked in `demo_seed_data.json` directly).

🔑🔥 **The actual cause is SHARED-REGISTER FIXTURE POLLUTION under
`fullyParallel: true`:** `clients[0]` picked a client **another spec had
created** — `workflows/client-crud.spec.ts` fills name/type/email/phone and **no
address field at all**, reproducing the three-present-one-absent signature
exactly.

🔑🔥🔥 **THE GENERALISATION THAT SURVIVES: any assertion that picks "the first
row" of a SHARED collection is a coin toss in this suite.** Fix is
**deterministic selection** (choose a row carrying the include set), which keeps
a real value assertion instead of retreating to a structural one. The branch also
stopped *contributing* to the hazard — its booking fixture no longer leaves a
name-and-type-only row in a register every other spec reads.

⚠️ The broader claim still stands, now demonstrated three ways: **the CI data
surface is narrower and less stable than the demo seed implies** —
`winProbability` never served (#774), the segment `entityType` mapping (#773),
and this fixture pollution.
🔑 **I recorded a plausible mechanism as fact from one signature. Third time
tonight** (after `ARInvoice.customerId` and the `type`-vs-`config.widgets`
n=1 correlation). **A signature consistent with a theory is not evidence for it
until you check what ELSE it is consistent with.**

### The E2E suite's locale is per-app, and specs get it wrong both ways

🔑 **Check which locale an app's instance actually renders before writing or fixing
a selector.** Measured 2026-09-01:

- **pipelinq renders ENGLISH** — `Products`, `Tasks`, `Queues`, `Contacts`,
  `Services` are all navClick targets.
- **stackiq ALSO renders English**, the manifest SOURCE. I first recorded it as
  Dutch and was wrong: I inferred the locale from the old dashboard spec, which
  asserted "Vernieuwen" and "Beheer van Organisaties" and **was itself failing**.
  Reading a broken test as evidence of what the app does is circular, and it cost a
  second red run.

🔑 **Never infer a locale from a FAILING assertion.** Read the manifest source and
`nl.json` and match BOTH. The tell that hid it here: three of the four stat tiles
(`Organisaties`, `Modules`, `Contracten`) are already Dutch words IN THE MANIFEST, so
they passed either way; only `Services` and `Object statistics`, the two with an
nl.json entry, actually discriminated.

stackiq had it wrong in BOTH directions at once: `sbom-import.spec.ts` waited on
`getByRole('tab', { name: 'Components' })` while nl.json maps that manifest label to
`Componenten`, so it died on a 60s click timeout that reads like a missing feature;
meanwhile the dashboard specs asserted Dutch strings that no longer existed at all.

🔑 A manifest label and its rendered text are different strings whenever nl.json has
a key for it. `"Services"` in the manifest renders `Diensten`. Assert what RENDERS,
or match both: `{ name: /Components|Componenten/i }`.

### A rename merges green, then breaks every OTHER spec (2026-09-01)

🔴🔥 **A PR into `development` SKIPS the E2E job; only the PUSH run has it.** So a
rename can merge with a full green tick and the damage appears afterwards, on
development, in specs the PR never touched.

**🔑 GET E2E BEFORE YOU MERGE: `gh workflow run "Code Quality" --repo <r> --ref <branch>`.**
The workflow declares `workflow_dispatch`, and the E2E job is gated on the
event NOT being `pull_request` — so a dispatch runs it on your branch. This is
the only way to see E2E on a change before it lands. Confirmed 2026-09-01 after
the history-routing sweep reddened three apps' development E2E behind 50 green
PR checks each.

⚠️ **A `pull_request` run can also simply never fire.** openregister#3303 got
6 checks (CodeQL, Analyze x3, conflict-markers, validate) and NO Code Quality
at all, while its sibling PR had 46 — the workflow has no paths filter and
should have run. `gh run list --branch <branch>` shows which workflows actually
started; a dispatch is the workaround. Counting checks against a sibling PR is
what catches it, not `pending == 0`.

pipelinq#1672 renamed the `Tickets` menu entry to "All tickets". Its own three
specs passed. **Eleven other specs** across `complaints`, `contactmomenten` and
`request-management` navigated by that label and all died:

```
waiting for locator(...).filter({ hasText: /^\s*Tickets\s*$/ })
TimeoutError: locator.waitFor: Timeout 10000ms exceeded  at revealNavEntry
```

🔑 **`navClick(page, label)` takes an EXACT label** and `revealNavEntry` builds
`/^\s*<label>\s*$/` from it, so ONE rename invalidates every caller at once. Before
merging any label rename, grep the suite for the old string:
`grep -rn "navClick(page, '<Old>'" tests/e2e/`.

⚠️ **Do not blanket-replace the string.** `clickQuickFilter(page, 'Tickets')` is a
`quickFilters[]` tab inside the index, a different control that keeps its own label.

- 🔴🔥**EVERY e2e STAND-DOWN I REMOVED WAS HIDING A REAL DEFECT** — 7 apps, 7 causes → [stand-down](reference_a-stand-down-is-where-defects-hide.md). A HOLLOW passing test is worse than a skipped one.
- 🔴🔥**E2E LIES ITS OWN WAY**: first-run overlay → [first-run-overlay](reference_a-first-run-overlay-breaks-every-e2e-that-clicks-behind-it.md) · [bruteforce](reference_bruteforce-disable-flag-is-not-a-kill-switch.md) · unseeded blames the API → [unseeded-e2e](reference_an-unseeded-e2e-run-blames-the-api.md) · run over an edited tree → [e2e-vs-edits](reference_an-e2e-run-over-a-tree-you-are-editing-describes-no-commit.md) · OR enforces 13/185 → [or-e2e-subset](reference_openregister-ci-runs-13-of-185-e2e-tests.md). ⚠️PRs into development SKIP E2E; the PUSH run has it.
- 🔴🔥**MOVING OFF HASH ROUTING HOLLOWS THE E2E SUITE**: `#/x` under `createWebHistory` goes NOWHERE; larpinq had 37/52 asserting the dashboard while GREEN → [hash-to-history](reference_moving-off-hash-routing-silently-hollows-the-e2e-suite.md). 🔑deep-link by PATH.
- 🔴🔥**THE NODE I TESTED IS NOT THE NODE THAT RUNS**: the e2e-proven one is in ZERO live flows → [tested-not-run](reference_the-node-i-tested-is-not-the-node-that-runs.md). 🔑tally `nodes[].type` across live flows.
- 🔴🔥**NO `type:"integration"` WIDGET CAN RENDER ON CI**: OR gitignores `/js/`, CI runs composer only → [no-widget-on-ci](reference_no-integration-widget-can-render-on-ci.md). 🔑PROBE `integrations.has(id)` and skip with the reason.
- 🔴🔥**A PHPUNIT ANNOTATION WRITTEN IN THE PROSE ERRORS EVERY TEST IN THE CLASS**: PHPUnit parses tags ANYWHERE in a docblock; local phpunit printed OK both times, CI failed both → [annotation-in-prose](reference_a-phpunit-annotation-in-the-prose-errors-every-test.md). 🔑also holds `failOnRisky`: 2 risky ⇒ 3052 passing tests exit 1.

## Mocks and test doubles

### 🔥🔥🔥 A MOCK HID A FILE THAT DID NOT EXIST — "requirement with no implementation"

opencatalogi #845/#846, 2026-08-11. gate-57 flagged
`DownloadService::createPublicationFile` as an orphaned write capability. The
inversion: it was **a requirement with no implementation**, not an
implementation with no requirement. Four independently fatal facts:
1. zero production callers;
2. `PublicationService::download()` streamed OR's zip with **no PDF** (DWN-OR-001
   requires one);
3. its `saveToNextCloud` branch did exactly what **DWN-OR-003 forbids**;
4. **`lib/Templates/publication.html.twig` DID NOT EXIST** — the code could not
   have run end to end in *any* environment.

🔑🔥 **Every existing test mocked `createPdf()` — which is precisely why the
missing template never surfaced.** A mock replaces the boundary *and* everything
the real code would have touched behind it. 🔑 If a test mocks the step that
loads an asset, nothing in the suite asserts the asset exists. The new test
renders the **real** template and was proven both ways (remove it →
`Twig\Error\LoaderError`; restore → OK).

✅ Deleting the three `saveFileToNextCloud*` tests was legitimate here — **the
method they tested was removed as a spec violation**, and a
`testSaveFileToNextCloudMethodDoesNotExist()` regression guard replaced them,
following the file's own precedent. 🔑 That is the shape that makes a test
deletion honest: the subject is withdrawn, and a guard asserts it stays gone.

⚠️🔥 **Confirmed again**: opencatalogi's most recent **push-scoped** run was
**fully green while the tree still carried the gate-57 finding.** Push scope
marks untouched findings non-blocking. **Only a `workflow_dispatch` full-scope
run is honest** (bearing in mind gates 29/47/48/61 need a diff and can only run
on a PR).

### 🔴🔥🔥🔥 A MOCK SHAPED TO THE CALLER, NOT THE COLLABORATOR

pipelinq **#773**, root cause confirmed against source: OpenRegister's
`SchemaMapper::find()` is `(string|int $id, ?array $_extend, bool $_rbac, bool
$_multitenancy)` — **`$published` was removed**. `SegmentService::resolveSchemaProperties()`
still calls it with `published: null`, PHP raises **`Unknown named parameter
$published`**, a local `catch (Throwable)` swallows it, and it surfaces as
*"no schema mapping configured"*. **No segment can be created on any current
OpenRegister.**

🔑🔥 **The unit suite stays green only because its fake `SchemaMapper` still
declares `$published`** — **the mock is shaped to the CALLER rather than the
COLLABORATOR**, so it can never detect the collaborator's signature changing.
🔑 Any hand-written test double for a class you don't own is a **second,
unversioned copy of that class's contract**. When the real one moves, the double
keeps the suite green over broken production code.

✅ This vindicated **removing** the e2e test rather than repairing it: it asserted
a 400 on two invalid rule trees, and **a VALID tree returned the byte-identical
400.** Green while proving nothing about validation — the same shape as the
launchpad `403` with two `forbidden()` branches.

⚠️ Two more from the same round:
- **"6 failed" was 5 failed + 1 FLAKY that passed on retry** — read the flaky
  bucket before calling something a regression.
- **`cn-action-item-<slug>` is real on the `NcActionButton` vnode, but
  `renderInlineAction` does not forward it** onto the single-action inline
  control. Fixed structurally **with a count assertion, so a page growing a
  second action FAILS rather than silently invoking the wrong one.**
- A 60s timeout was **six navigations in one test** — fixed by removing the
  redundant reload, **not** by raising the budget.

## Passes locally, fails in CI

### 🔥🔥 `simplexml_load_file()` FAILS inside NC's runtime — passes locally, fails in CI (2026-08-10)

NC's `lib/base.php:656` installs `libxml_set_external_entity_loader(fn() => null)`,
and **`simplexml_load_file()` resolves THE FILE IT WAS HANDED through that
resolver** — so it dies with *"Failed to load external entity because the
resolver function returned null"* on a perfectly ordinary local path.

🔑 **It passes locally and fails in CI**: a unit bootstrap that falls back to OCP
stubs never loads `base.php`, so the call succeeds there. doriath#190 had 4 tests
failing on **both** PHPUnit legs while green locally, for exactly this reason.

✅ **Fix: `file_get_contents()` + `simplexml_load_string()`**, and print libxml
errors so the next parse failure names itself.

⚠️ Vindicates parsing `info.xml` with a real XML parser: doriath's carries
**three `<database>` elements (the first `min-version="10"`)** *and* a comment
discussing `<nextcloud min-version="32"/>` **in prose**. A grep reads any of
them as the floor; an XPath is immune.

⚠️🔥 **A `git stash` inside an A/B harness silently reverted the fix**, so the
"original" was run **twice** and produced a plausible *"both arms fail"*. **The
tell was the differing second stack line.** Same family as the auto-discovered
PHPMD baseline: *ask what would make these arms differ.*

⚠️🔥 **The peer-pruning signature is a huge lockfile diff with mass deletions.**
doriath#185's only `package.json` change was an unrelated major —
`@nextcloud/eslint-config` `^8.4.1`→`^9.0.1`, which declares `peer eslint@">=10"`
against a repo pinning `^8.56.0` — so **`npm ci` never resolved and every
frontend job died in 5–14 s, none of them on its own subject matter**. The
**3064-line lockfile diff with 1914 deletions** was the tell. It could not be
reconciled: 9.0.1 was baked into the lockfile tree.

## Live verification and test environments

- 🔥 [Parallel browser agents on ONE fallback instance fabricate phantom defects](reference_browser-pool-fallback-collision-phantom-defects.md) — verify MCP instances exist before fanning out.
- 🔥🔥 [nldesign e2e DEAD + `OC.Notification` REMOVED NC34](reference_nldesign-e2e-harness-and-nc34-toast-removal.md) — 56 toast calls silently aborted. ⚠️ NC34 also removed the app-menu anchor list.
- 🔥🔥 procest live-e2e ([harness](reference_procest-live-e2e-matched-instance-and-vue2-harness-deps.md) · [Vue-3 build+CnAppRoot crash](reference_procest-vue3-live-build-recipe-and-cnapproot-compat-crash.md)) — verify on matched instance.
- 🔥🔥 [e2e + deploys silently hit the SHARED container](reference_e2e-silently-targeted-shared-nextcloud-container.md) — `docker ps -qf name=` is a SUBSTRING match.
- 🔴🔥**HAND-REPAIRED THE BOX, THEN 'VERIFIED' ON IT**: the repair WAS the missing feature → [hand-repair](reference_repairing-the-box-by-hand-then-testing-on-it.md). 🔑ask what INSTALLS this normally.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (24)

- [[live-api-and-frontend-test-every-change]]: Ruben 1 Dec 2026: unit tests + psalm are not enough; every change gets real API calls and a real frontend check on a running instance before descriptions or replies claim it works.
- [[persona-test-agents-report-false-positives-from-their-auth-context]]: Agentic persona testing (Softwarecatalogus, Feb 2026) kept reporting RBAC leaks that were the tester's own login or admin rights; Ruben ruled it a proof of concept, prone to false positives and negatives, never the verdict
- [[a-first-run-overlay-breaks-every-e2e-that-clicks-behind-it]]: Fixing an overlay so it finally OPENS breaks every e2e spec that clicks the app behind it — the modal-mask intercepts pointer events and the failure reads as a missing element, not as an overlay
- [[a-phpunit-annotation-in-the-prose-errors-every-test]]: PHPUnit parses annotations anywhere in a docblock, so naming a tag inside explanatory prose errors every test in the class, and local phpunit does not catch it.
- [[a-stand-down-is-where-defects-hide]]: Every e2e skip removed in the 2026-08-24/25 sweep was hiding a real defect, not an environment problem — six apps, six distinct causes
- [[an-e2e-run-over-a-tree-you-are-editing-describes-no-commit]]: A 17-minute Playwright run against the bind-mounted working tree reported a failure caused by a half-applied edit — a state that existed for seconds and was never a commit
- [[an-unseeded-e2e-run-blames-the-api]]: openregister's sharing e2e specs need tests/e2e/ci/seed.sh first; without it they fail with `object create failed: {\"message\":\"\"}`, which reads as an API bug and is not one
- [[browser-pool-fallback-collision-phantom-defects]]: Two parallel test agents falling back onto the SAME browser MCP instance fabricate convincing phantom defects (route hijack, wrong page content) — verify anomalies on a quiet browser before filing
- [[deferred-register-import-invalidates-every-e2e]]: A register fragment is inert until imported — e2e run before the import tests the OLD app and fails on missing data, looking exactly like broken UI
- [[e2e-silently-targeted-shared-nextcloud-container]]: Two separate mechanisms by which e2e suites and deploy scripts silently hit the SHARED nextcloud container instead of their own isolated one — invalidating results and writing into other people's checkouts
- [[field-dropped-at-http-boundary-both-sides-tested]]: A new parameter existed on BOTH sides of an HTTP boundary and not IN it — the route destructured a fixed field list — so caller tests and workload tests both passed while the feature was dead; the symptom was a misleading ENOENT
- [[ios-xcuitest-and-swiftui-traps]]: iOS simulator/XCUITest traps met building keepiq's SwiftUI app: the system Save Password prompt, lazily built Form rows, an app-wide tap gesture eating taps, no app group in unsigned builds, focus in sliding sheets
- [[live-checking-keepiq-needs-an-unlocked-vault-and-the-master-password-is-not-guessable]]: Every keepiq vault page redirects to /lock until the vault is unlocked, so a live check needs the admin master password; agents may not guess it or make test accounts, and resetting the suite destroys the vault contents.
- [[moving-off-hash-routing-silently-hollows-the-e2e-suite]]: Moving an app from hash routing to createWebHistory turns every test that navigates by location.hash into a no-op that still passes. Found in 4 apps; larpinq had 37 of 52 tests asserting against the dashboard while green.
- [[newman-cookie-jar-runs-as-whoever-authed-last]]: Newman keeps ONE cookie jar per host and Nextcloud resolves the session BEFORE the Basic header — so a non-admin authz request silently runs as admin and every 403 assertion reads 200
- [[nextcloud-412-is-csrf-not-a-precondition]]: Newman got 412 on every planix API call. Not a missing seed and not an app precondition — Nextcloud's CSRF rejection, because the collection never sent OCS-APIRequest. Behind it, an undefined Postman variable passed through literally and failed format:uuid.
- [[nldesign-e2e-harness-and-nc34-toast-removal]]: nldesign Playwright suite was DEAD (global-setup raced Vue login); reviving it exposed that OC.Notification is GONE in NC34 and silently broke 56 admin flows
- [[no-integration-widget-can-render-on-ci]]: OpenRegister gitignores /js/ and force-tracks three files that do not include openregister-integration-global; CI installs it with composer only, so the shared client integration registry never exists and NO integration widget can render there, for any app.
- [[openregister-ci-runs-13-of-185-e2e-tests]]: openregister's CI Playwright job runs tests/e2e/ci (13 tests), not the 185-test project; a green Code Quality run is not evidence any e2e ran
- [[pipelinq-manifest-e2e-and-openbuild-dupreg]]: pipelinq manifest-shell e2e rewrite rules + openbuild duplicate-register 500 fix + e2e login fragility
- [[procest-live-e2e-matched-instance-and-vue2-harness-deps]]: How to stand up procest's live-NC e2e matched instance + the Vue-2-isms in its e2e harness that break under pure Vue 3
- [[procest-vue3-live-build-recipe-and-cnapproot-compat-crash]]: How to build a real app (procest) on the Vue-3 lib + the CnAppRoot @vue/compat renderSlot crash the live 8080 test caught
- [[repairing-the-box-by-hand-then-testing-on-it]]: I hand-repaired the dev instance, then \"verified\" a fix against it; the tests passed locally and failed on a clean CI install, because the repair was the thing under test.
- [[the-node-i-tested-is-not-the-node-that-runs]]: Two \"ask a person\" flow nodes exist; the Playwright-proven one appears in zero live flows, and the one that runs left 27 of 30 tasks answerable by nobody.

<!-- MEMBERS:END -->
