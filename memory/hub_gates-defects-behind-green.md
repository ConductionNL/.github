---
name: hub_gates-defects-behind-green
description: "Real product defects (IDOR, leaks, 500s, never-routed endpoints, dead code) that a green gate or suite was hiding"
metadata:
  type: reference
  node_type: hub
  hub: dead-gates
  visibility: public
---
# Gates: defects behind green

**Belongs here:** the actual bug found once a gate or suite was made honest: cross-tenant reads and IDORs, endpoints that were never routed or resolve to a missing method, dead listeners and widgets, settings that never persist, refactors that deleted logic.

**Not here:** why the gate missed it → [[hub_gates-detection-logic]], [[hub_gates-scope-and-baselines]] or [[hub_gates-workflow-wiring]] · why the suite missed it → [[hub_gates-tests-e2e-and-coverage]] · OpenRegister query traps → [[or-gotchas]]

Part of [[dead-gates]].

## Contents

- 🔴🔥🔥🔥 Variant 22 — a listener NO REGISTRAR REFERENCES, enforcing a spec requirement
- ⚠️ decidesk: the frontend migrated, the PHP never did — a guard that has NEVER executed
- 🔴 A REAL user-facing defect found by the newly-honest suite
- 🔴🔥🔥 TWO user-facing defects a healthy 200 was hiding
- 🔴🔥 The product defect underneath: a 400 swallowed into `return null`
- 🔴 A cache that has NEVER cached, and said nothing
- ✅ A stub that claimed spec coverage for behaviour implemented elsewhere
- 🔴🔥🔥 EVERY slug-keyed relation filter matched ZERO rows on a healthy 200
- 🔴🔥 Three more silent-nothing defects in one repo
- 🔴🔥🔥 ADR-005's PHP HALF WAS NEVER MIGRATED — the app ships 500s
- 🔴🔥🔥 `LOWER(slug) … LIMIT 1` with NO `ORDER BY` — two schemas collapsed into one
- 🔴🔥 A webhook route that was NEVER ROUTED — and a test that "proved" its signature check
- 🔴 A REAL user-facing bug found only by looking — "Widget unavailable"
- 2026-08-08 — 🔴🔥🔥🔥 opencatalogi `GET /api/listings` LEAKED EVERY OBJECT ON THE INSTANCE
- 2026-08-08 — the unscoped-read shape CONFIRMED IN A SECOND REPO, different mechanism
- 2026-08-08 — 🔴🔥🔥🔥 a "cleanup" refactor DELETED THE BODIES OF 16 `if` STATEMENTS
- 2026-08-08 — 4th "zero callers" outcome: the ORPHANS WERE THE SAFE PATH
- 2026-08-08 — shillinq: 3rd confirmation of the unscoped read, and a portal that was NEVER ROUTED
- 2026-08-08 — 🔴🔥🔥🔥 `PUT /api/settings` resolves to a NONEXISTENT METHOD in 12 of 16 apps
- 2026-08-08 — `settings#update`: 7 of 10 merged, and the ONE that was blocked was blocked correctly
- 2026-08-08 — two real defects found while adding `update()`
- 2026-08-08 — decidesk `outcome` conditional (PR #436): OpenRegister does NOT enforce `if`/`then`
- 2026-08-09 — the EML IDOR, SETTLED: unguarded but NOT exploitable. Both positions were half right.
- 🔴🔥🔥 pipelinq: the ISSUE'S OWN RECOMMENDATION would have deleted live code
- 🔴 openregister: 2 of 6 IDOR findings were REAL — a credentialed arbitrary read

## 🔴🔥🔥🔥 Variant 22 — a listener NO REGISTRAR REFERENCES, enforcing a spec requirement

procest's `ChecklistRunImmutabilityListener` (REQ-IC-8) was dead **twice over**:

1. **No registrar referenced it**, so it was never subscribed and never ran; and
2. it declared the **post-persist** `ObjectUpdatedEvent`, which is dispatched **after the row is
   committed, with no transaction** — so even correctly registered it could not have undone
   anything.

🔑🔥 **Gate-6 (orphan-auth) cannot see this class of defect at all** — the entry point is
`handle()`, which *is* referenced by the interface, so the guard looks alive. The dead thing is the
SUBSCRIPTION, not the method. **Ask of any listener: what registers it, and does its event fire
before or after the write it claims to block?**

✅ Fixed by subscribing to the pre-persist stoppable `ObjectUpdatingEvent`/`ObjectDeletingEvent`
(`stopPropagation()` → `HookStoppedException` before the write), reading the **stored** state
rather than the payload, with a test for that bypass. Three revert controls, each failing for the
right reason.

## ⚠️ decidesk: the frontend migrated, the PHP never did — a guard that has NEVER executed

Motions became `decisionType=motion` decisions per ADR-005/006; `src/store/store.js` already remaps
them, but **40+ PHP call sites did not follow**. `MotionLinkResolver` and `VotingRoundGuard` swallow
the failure and three callers read `null` as *"no meeting context"*, so the **per-governance-body
chair guard has never run**. And the four tests that would catch it die on the same defect.
🔑 A half-completed migration can silently disable an authorisation check on the un-migrated side.

## 🔴 A REAL user-facing defect found by the newly-honest suite

shillinq's Slice-04 **JSON controllers were registered on the SPA page paths their own manifest
declares**, so clicking "BBV dashboard" returned **"Access forbidden — CSRF check failed"**. Proven
across two deliberate commits: **7/7 RED** on the unfixed tree (the failure body is literally
Nextcloud's `guest-box` CSRF page), **7/7 GREEN** after.

## 🔴🔥🔥 TWO user-facing defects a healthy 200 was hiding

- **The bookings calendar showed an empty grid to real users.** `CalendarView.fetchBookings()`
  unwrapped `data.results`; the controller returns `{"bookings": […]}`. Nothing 404s, nothing
  errors. 🔑 The proof the data was always there: `ci-seed.sh` reads the **same endpoint** and gets
  its 10 rows.
- **`BookingConflictDialog` was mounted without `:open`**, and gates its whole template on
  `v-if="open"` with `default: false` — so the 409 override flow rendered **nothing**. 🔑 It surfaced
  only because a round made the test assert the POST **status code** *before* looking for the
  dialog: the status assertion passed, which **moved the defect from server to modal in one run.**

## 🔴🔥 The product defect underneath: a 400 swallowed into `return null`

`useFlowStore` starts with `name: ''`; only `open('new')` names the flow, and `open()` runs at the
**tail** of `load()` behind `await GET /api/flows` — a list a blank flow does not need. The sidebar
is already interactive because `nodeCatalog` was filled by the *index* page. So there is a window
where Save posts a nameless flow → **400 "A flow needs a name."** → `store.save()` swallows it into
`return null` → `onSave()` never routes.

🔑 **No server log** (a 400 `JSONResponse` is not an exception) and **nothing rendered client-side**:
a user who clicks Save fast enough gets **total silence**. Filed nextcloud-vue#607.

⚠️ Related: `FlowController::run()` let `FlowDeadEnd` escape as a bare HTML **500**; phpstan then
correctly called the new catch dead, because **`queue()` threw it and nothing declared it** — that
undeclared contract is *why* it reached HTTP as a 500. Now a 409 naming the offending node ids.

## 🔴 A cache that has NEVER cached, and said nothing

openregister's `SchemaCacheHandler` and `FacetCacheHandler` query
`openregister_schema_cache` / `openregister_schema_facet_cache` — **no migration has ever created
either table**. 33 + 22 Postgres `relation does not exist` errors in a single openbuild run. The
`catch` whose comment says *"allows the app to work even if the migration hasn't been run yet"* logs
at **`debug`**. Reached from `SaveObject`/`DeleteObject` — the hot path for every app. Filed
openregister#2367.

🔑 A fallback that logs below the visible level converts a permanent outage into a permanent silence.

## ✅ A stub that claimed spec coverage for behaviour implemented elsewhere

softwarecatalog#442 (merged): `createUserForContactIfNotExists()` **never created a user — it only
logged.** Real provisioning survived a listener refactor and lives in
`ContactPersonHandler::createUserAccount()`. The stub also carried a **`@spec` anchor**, claiming
coverage for the real behaviour.

🔑🔥 Its only references were two `expects($this->once())` in a test class whose `setUp()` calls
**`markTestSkipped()` before building any mock** — so **nothing ever asserted the call**. A dead
stub, held in place by a dead test, claiming a live spec.

## 🔴🔥🔥 EVERY slug-keyed relation filter matched ZERO rows on a healthy 200

decidesk writes `relations: [{register, schema, id}]`; **OpenRegister keys `_relations` by the
property PATH it walked** (`relations.0.id`), never by slug. So **every vote tally computed 0/0/0
regardless of votes cast** — no error, no 404, no log. 11 more such filters remain.

⚠️ Same family, same repo: **28 `findAll()` sites in 14 files** pass `register`/`schema` at top level
while `prepareFindAllConfig()` reads only `filters.*`, so `MagicMapper` returns `[]` after a
warning. Reporting, dashboard, export, quorum and search paths are **all silently empty**.

## 🔴🔥 Three more silent-nothing defects in one repo

- **Six dashboard widgets built, never imported, never slotted** — emitted no markup and **no
  warning**, while the spec names each by id and slot.
- **The notification toggles were dead for real users** — nc-vue v9 wants `modelValue`; the Vue-2
  `:checked`/`@update:checked` pair fell through to the raw `<input>`, so **the box looked right and
  nothing was ever handled**.
- **Custom detail tabs never received `objectId`** — `CnDetailPage`'s slot binds only `item` and
  `widget`, so tabs rendered empty state with **zero network calls**. 31 tabs still affected; the
  real fix is one line upstream in nc-vue.

## 🔴🔥🔥 ADR-005's PHP HALF WAS NEVER MIGRATED — the app ships 500s

`Motion`/`Amendment` are **deliberately** absent (`RegisterJsonTest.php:177` asserts their absence,
per ADR-005 folding them into `Decision`), but `MotionController:231`, `MotionService:185/217/257`,
`VotingService:131` and `ApiController::RESOURCE_MAP` **still address the deleted slugs**.

🔑 Proof these are real, not cascade artefacts: *"unknown motion is 404 not 500"* → **500**, and
*"invalid subjectType rejected (400)"* → **500**. A WIP branch predicted this and was explicitly not
merged; **the schema deletion reached `development` without its PHP half.** Fixing the fixtures would
paper over live 500s.

## 🔴🔥🔥 `LOWER(slug) … LIMIT 1` with NO `ORDER BY` — two schemas collapsed into one

`VatReturn` and `VATReturn` both shipped. OpenRegister resolves slugs case-insensitively with **no
deterministic ordering**, so they were **one addressable schema** and writes were validated against
**whichever row the planner returned**. 🔑 A non-deterministic `LIMIT 1` is a correctness bug that
presents as intermittent validation failures. ✅ A `check:registers` slug-collision check now fails
RED on `vatreturn`.

⚠️ Same family, same repo: **ADR-037 CONCATENATES `required` lists** across manifest fragments. Two
fragments declaring `Calendar` with divergent `required` produced a schema **no payload could
satisfy**. And **`Verplichting` is two different concepts under one Dutch word** — a product decision.

## 🔴🔥 A webhook route that was NEVER ROUTED — and a test that "proved" its signature check

shillinq's payroll webhook collection pointed at `/api/payroll/webhook`, which **has no route**: GET
hit the SPA catch-all (**200 HTML**), POST returned **405**. 🔑 *The signature check it claimed to
prove was never running.* Two assertions, both meaningless.

⚠️ And **81 shipped seeds across ~28 schemas still cannot import** — `ImportHandler` only **warns**
and `occ app:enable` **exits 0**, so a broken seed is invisible until an endpoint merely looks empty.
✅ A `check:seeds` ratchet now pins it (89 → 81).

## 🔴 A REAL user-facing bug found only by looking — "Widget unavailable"

portaliq's page 9 carried a top-level `widgets` entry with `widgetKey: "version-info"`, resolving
against the **custom registry, which registers nothing**. Users saw an orange
**"Widget unavailable / version-info"** box under Save. It also **duplicated**
`config.sections[0].widgets[0]`, which already renders that card — so "fixing" it by registering the
key would have rendered it twice.

✅ Before/after proven by **patching the bundle in-flight in the browser** — same deployed bytes,
only the manifest differed; clearing the cache brought the error box back, confirming the shared
instance was never modified.

⚠️ **nextcloud-vue#610** filed: `widgetDisplayTitle()` returns `content.title || undefined` for
`ownsTitle` types and **never falls back to `def.title`**, so six authored titles render as generic
labels ("Account details" → **Data**, "Attachments" → **Files**). Silent, no warning.

## 2026-08-08 — 🔴🔥🔥🔥 opencatalogi `GET /api/listings` LEAKED EVERY OBJECT ON THE INSTANCE

`#[NoAdminRequired]`, and when the register was **unconfigured** it built **no `@self` filter** and
called `searchObjectsPaginated([])` — **every object across every register and every schema on the
whole instance.** `destroy()` **in the same file** already refused to run scope-less; `Listings` was
simply the one controller never converted to the `ResolvesRegisterConfiguration` trait that **six
siblings** already used. ✅ opencatalogi#828.

🔑🔥🔥 **SIX EXISTING TESTS HAD TO BE CHANGED — they were PINNING THE VULNERABILITY AS CORRECT.** The
suite was not silent about this; it was *asserting* it. The can-fail proof prints the leak itself:
`searchObjectsPaginated([], ...): array was not expected to be called`.

🔑 **The shape, fleet-wide:** an `#[NoAdminRequired]` list/search endpoint where an *unresolved*
register/schema degrades to an **empty filter array** instead of a refusal. Not a missing guard — a
guard that **evaporates when configuration is absent**. The tell is a sibling method in the same
class that *does* refuse. Broadcast to all 11 remaining per-app agents.

⚠️ Three OR facts make a broken scope look like a working one: filters must be nested under **`@self`**
(bare `owner` AND dotted `@self.owner` both return **zero**); `deleteObject()` is a **soft** delete;
and an empty filter, a wrongly-nested filter and a correct filter all look alike in source.
⚠️ And for portal apps: *"it is public, so unauthenticated is correct"* is right about
**authentication** and says **nothing about scoping**. Judge the two separately.

## 2026-08-08 — the unscoped-read shape CONFIRMED IN A SECOND REPO, different mechanism

portaliq had opencatalogi#828's shape (✅ portaliq#65): `scopedFilters()` added **no filter** on an
empty `scopeField`, `verifyScope()`'s per-row check was **itself guarded by `$scopeField !== ''`** so
it was a **no-op**, and `findAll()` ran with `_rbac:false, _multitenancy:false`. Nothing validated
`scopeField` anywhere; the schema types it as a bare `string`.

🔑🔥 **The tell: `?? 'subjectRef'` catches absent and null but NOT `""`.** An empty string passes every
`??` default and **disables every `!== ''` guard** — so the guard and its absence are the same code.

⚠️ Fixed at the *inbox* layer so `activePortalPages()` — which uses an empty scope **deliberately**
for config objects — keeps working. `via` and `scopeClaim` still count as scoping, pinned by a
positive control. **No existing test had to be changed** (unlike opencatalogi, where six were pinning
the vulnerability as correct). Can-fail proof prints the leak: `readCollection('procest','message','','s1',…)`.

## 2026-08-08 — 🔴🔥🔥🔥 a "cleanup" refactor DELETED THE BODIES OF 16 `if` STATEMENTS

softwarecatalog `651a055f` — *"refactor: Replace else clauses with early returns — remove
ElseExpression suppressions"*, 24 files — **left the conditions and deleted the bodies**. Effects:
**two controllers returned HTTP 200 on error**; ArchiMate status pinned to `[]`; the ambtenaar
`?organisation=` filter silently dropped; e-mail names pinned to `"Gebruiker"`; and **five
`is_array()` guards became unconditional method calls** — latent fatals. ✅ softwarecatalog#455.

🔑🔥 **This was authored to satisfy PHPMD's `ElseExpression` rule.** The gate demanded the shape and
the shape was delivered without the semantics. **A quality rule that constrains STRUCTURE cannot tell
a correct restructure from a gutted one** — and no gate in the fleet caught it; the agent had to
write a token-stream detector.

### Fleet check — and the search that "found nothing" FAILED ITS OWN POSITIVE CONTROL

`gh api search/commits` for the commit title **did not return `651a055f`**, the commit I already knew
existed, and rate-limited partway through the loop (403 mid-output). **Every "no hits" it produced
was worthless.** Verified by fetching commits directly instead.

Built a detector (`if (...) {` whose body, after ignoring removed lines, is empty) and **validated it
before trusting a zero**:

| repo | commit | gutted |
|---|---|---|
| softwarecatalog | `651a055f` | **31** ← positive control |
| larpingapp | `0c7f2511` (identical title) | 0 |
| docudesk | `1516ac3e`, `a59752fa` | 0 |
| pipelinq | `58728bf7` | 0 |
| launchpad | `99e68389` | 0 |

**The defect is softwarecatalog-specific.** larpingapp's same-titled commit is a *correct* refactor
(every hunk preserves semantics — checked by eye as well).

🔑 A first, narrower detector returned **2** where the truth was ~16, because it only matched when the
`if` LINE ITSELF was added. It would have reported 0 elsewhere and I would have believed it.
**Calibrate a detector against a known positive BEFORE reading its zeros — a detector that under-
counts on the case you know about is manufacturing absences on the cases you don't.**

## 2026-08-08 — 4th "zero callers" outcome: the ORPHANS WERE THE SAFE PATH

softwarecatalog#456: `GET /api/user-groups/config` returned the **union of four admin-guarded
getters** to any logged-in user. **Those four guarded getters have ZERO callers.** So the tempting
"delete the dead code" move would have left **the unguarded aggregate as the only reader** — deleting
the guards and keeping the bypass. ✅ Merged; gate-9 went 10 → PASS.

🔑🔥 Now four recorded outcomes for one finding shape: softwarecatalog(earlier)=DELETE (weaker seam,
no IDOR guard) · doriath=WIRE (20,433 hidden) · larpingapp=WIRE (unreachable surface) ·
softwarecatalog(#456)=**the orphans were the CORRECT implementation and the live path was the bug**.

## 2026-08-08 — shillinq: 3rd confirmation of the unscoped read, and a portal that was NEVER ROUTED

- ✅ **#474 IDOR** — `?? ''` combined with a `!== '' &&` guard meant **`canAccess()` was NEVER
  called**; orphan appointments readable cross-tenant. Can-fail proof states it perfectly:
  **`200 is identical to 404`**. Third repo, third mechanism, same `""`-not-null tell.
- ✅ **#468 — the accountant portal was never routed.** Manifest page, view, API client and
  controller **all shipped**; **no route**. It 404'd for every user. Same family as larpingapp's
  unreachable `EventRoster` and softwarecatalog's importer-less `Configuration.vue`: **shipped,
  registered, unreachable.** gate-14's other 5 findings were FPs — `Routes::standard()` registers them
  at `openregister/lib/AppHost/Routes.php:115–122`. gate-14 **7 → 5**.
- ⚠️ **#472** — an **undeclared** hard OpenRegister dependency where **`routes.php:39` fatals the WHOLE
  route table** if the dependency is absent. ⚠️ **#475** — `ReportDataTrait` does an **unscoped GL
  read across 7+ generators**.
- ⚠️ **#449 CLOSED as superseded**, proven not assumed: its 1375-line backfill targeted **227 schemas
  of which 227 already had audit trails, 0 missing**. Controls: a bogus key → 0, and
  `x-openregister-rbac` → 113/227, proving the lookup discriminates.
- ⚠️ **gate-30's log is 0 BYTES here too** — third repo. Its PASS is not evidence anywhere.
- ⚠️ Its local `.github` was **38 commits behind**; it re-ran from a pristine `origin/main`.
  **A stale gates checkout is a different program from the one CI runs.**

**shillinq full-tree: 14 gates / 647 findings.** 5 PRs merged.

## 2026-08-08 — 🔴🔥🔥🔥 `PUT /api/settings` resolves to a NONEXISTENT METHOD in 12 of 16 apps

Ruben, on being shown gate-5/#265: *"But doriaths settings controller should have an update function"*.
Measured across all 16 on `origin/development`:

- **Has `update()`**: openregister, docudesk, procest · **Uses the AppHost generic**: launchpad
- **MISSING — 12**: opencatalogi · openconnector · pipelinq · shillinq · scholiq · nldesign ·
  openbuild · doriath · softwarecatalog · portaliq · larpingapp · decidesk

🔑🔥🔥 **The mechanism is the finding.** `Routes::standard()` routes `settings#update`, and
`Bootstrap::aliasControllerUnlessLeafDefinesIt()` **skips the generic the moment an app defines ANY
`SettingsController`.** So adding a controller for an *unrelated* purpose — nldesign's theming,
softwarecatalog's ArchiMate config, openconnector's lone `rebase` — **silently deletes an unrelated
route's implementation.** Nobody removed anything; a class was added.

⚠️ **This is why no gate caught it and no human noticed**: the route exists, the controller exists, the
class name matches. Only the *method* is absent, and nothing in the fleet cross-checks a routed
`controller#method` pair against the class that will actually be resolved after aliasing.

**procest hit it live** — `enforcement.js::saveLhsMatrix()` sends exactly that request and it 500'd;
fixed in procest#766 (*"`update()` writes, `create()` delegates"*), which is the reference shape.
⚠️ CI structurally could not see it: **the file never changes, so it is never in diff scope.**

🔑 Two lessons beyond the bug:
1. **An alias/fallback that deactivates on the mere *presence* of a class is a silent-deletion
   mechanism.** Any "use ours unless the leaf defines its own" wiring needs a per-METHOD check, not a
   per-class one.
2. **A user's one-line domain observation beat 64 automated gates.** The gates measured route
   declarations and auth postures on this exact controller all day and none asked whether the method
   the route names actually exists on the class that resolves.

## 2026-08-08 — `settings#update`: 7 of 10 merged, and the ONE that was blocked was blocked correctly

**Merged to `development`**: portaliq#73 · scholiq#300 · opencatalogi#833 · pipelinq#736 ·
softwarecatalog#464 (route+method **added** — these were 405s) · decidesk#434 · openbuild#155 (the
real **500**s). ⚠️ The coordinator **re-verified after the auth outage by reading `development`
straight from the git remotes**, not by trusting an API response — the right move when the API had
just been lying about credentials.

🔴 **doriath#191 held, and the reason is a gate contradicting itself.** `Hydra Gates` FAILED on the PR
while **passing** on `development`. Cause was not a finding: `require-full-coverage` failed with
**`GATES THAT DID NOT RUN: 19 62 63`** — and **gate-63 is `settings-surface`, the PR's exact
subject**, which had **self-declared a structural skip** on the grounds that the diff *"touches no
spec file, manifest or menu-layout"*. 🔑🔥 **Both cannot be true.** This is the #242/#240 family
resurfacing *after* those fixes merged — a gate skipping the very change it exists to judge, then
failing the run for having skipped.

⚠️ **larpingapp#297 and shillinq#482 held** for the right reason too: they satisfy the name-subset
rule on *current* failures, but had **pending checks on names `development` does not fail**. Merging
would be reading an unfinished check as a pass.

## 2026-08-08 — two real defects found while adding `update()`

⚠️ **doriath#192 — a settings panel that has NEVER persisted.** `CONFIG_KEYS = ['register']` drops
**both** keys `PasswordPolicySection.vue` posts, and the endpoint returns **`{success: true}`
regardless.** 🔑 A write path that allowlists away its entire payload and still reports success is
indistinguishable from a working one at the UI.

⚠️ **opencatalogi: `@NoCSRFRequired` on the settings write is LOAD-BEARING** — `Settings.vue` (L749,
L970) calls it with a bare `fetch()` sending no `requesttoken`, so removing the annotation breaks
admin saves. **An admin-only state-changing endpoint with CSRF disabled is a genuine vulnerability**,
and closing it needs frontend work. Flagged, not silently "fixed" — the safe-looking edit would have
broken saving.

⚠️ Recipe correction: **`php:8.4-cli` lacks `ext-zip`**, producing ~10–14 spurious
`Class "ZipArchive" not found` failures in full suites. Mine to fix before reuse.

## 2026-08-08 — decidesk `outcome` conditional (PR #436): OpenRegister does NOT enforce `if`/`then`

Ruben: *"lets not require outcome in inflight-motions only at the end"*.

**Terminal states DERIVED, not guessed**: `decided`, `enacted`, `archived` — the register's own
`Decision.lifecycle` description says outcome is *"the voting result, **set when reaching
`decided`**"*, and `x-openregister-lifecycle.transitions` reaches `enacted`/`archived` **only through**
`decided`. ⚠️ **`withdrawn` deliberately EXCLUDED**: terminal in the graph, but the decision was never
*decided*, so demanding an outcome would **forbid withdrawing a draft**.

🔑🔥 **OpenRegister does NOT enforce conditional `required` — `if`/`then` is INERT.** `Db\Schema` has
no such field and `Schema::getSchemaObject()` rebuilds from a fixed key list. **Proven by a live probe
with positive controls** (missing unconditional `required` → invalid; enum violation → invalid;
**terminal `decided` with no outcome → VALID**). **So it shipped NO decorative schema constraint** —
enforcement lives at the transition guard, with a test pinning every transition target as
terminal-or-in-flight (XOR) so an **unclassified state fails the suite instead of silently skipping the
gate.**

### ❌ It RETRACTED its own headline number, and the retraction is the valuable part
It had reported *"8 of 19 seeds → 19 of 19"*. **False.** That came from an **in-memory probe that is
not a faithful model of the seed import path**. Measured live: **all ten "refused" seeds were on
`development` the whole time.** 🔑🔥 **The seed import path does not enforce `required[]` at all** — the
400s are on the **object-API** path, which is what the create form and #425's fixtures hit. Retraction
recorded in the commit and PR body.

⚠️ **And the same bad probe caused a real loss**: it rewrote three seeds' relations to `@ref:` tokens,
which **LOST a seed** — the token is **41 chars** against a **`varchar(36)`** column, truncated before
the write. **Caught only because the live decision count went 25 → 24**, not by any test. Reverted.
🔑 *A count you can watch is worth more than a suite that does not assert on it* — and `varchar(36)`
truncation is already recorded in this file from an earlier session.

### #425 can land — but its knock-on will NOT clear, and that is measured
The `required[]` blocker is gone; **a second, independent blocker sits underneath.** #425 migrated the
schema **slug** but not the **lifecycle vocabulary**: it writes `submitted｜debating｜adopted｜rejected`
and **all four are rejected by the `Decision.lifecycle` enum**, while the same payload with
`deliberating` validates. Remaining: `debating → deliberating` in three collections, and mapping
`MOTION_TRANSITIONS`/`AMENDMENT_TRANSITIONS` onto the Decision lifecycle — **`adopted`/`rejected` are
*outcome* values under ADR-005, not states.** Posted as evidence on #425; **it did not touch that PR —
another agent's.**

⚠️ Left undone **with reasons**, not silently: raw OR object-API writes bypass the guard (as they
already bypass the chair-only and quorum gates); OR's stronger hook
(`transitions[*].requires` → `LifecycleGuardInterface`) **fires only on UPDATE, never CREATE**, and
`LifecycleGuardRegistry::resolve()` is fail-closed — **shipping it untested would swap a decorative
constraint for a 500 risk.** Scope checked: **no other app** declares a `Decision` with the
`outcome`/`decisionDate` pair.

## 2026-08-09 — the EML IDOR, SETTLED: unguarded but NOT exploitable. Both positions were half right.

**Verdict**: there is **no ownership check anywhere on the call path** (position B correct), **and**
cross-user access is denied (position A correct, and correct about why). **The combination is not a
vulnerability — it is fragile.** ✅ docudesk#408 (evidence) + **#409** (adds `verifyFileAccess()`).

**Mechanism**: `preview($fileId)` → `EmlPreviewService::renderOriginalPreview()` → OR
`FileService::getFileById()` → **`IRootFolder::getById()` — ROOT scope, not the user folder** — then
`checkOwnership()`, which is only `$node->isReadable()` and **whose own docblock says the
owner-vs-session comparison is deliberately omitted.** `IRootFolder::getById()` is
`Root::getByIdInPath($id, '')`; empty path ⇒ `$user = null` ⇒ the mount cache is queried **across all
users**, then intersected with the **current session's** mounts. 🔑 **That intersection is the entire
protection.**

⚠️ **What breaks it**: any caller that reaches `getFileById()` **without a session** — a background job,
an `occ` command, a system-context call. With `$user === null` the root-scope lookup resolves **any
user's file**. `EmlPreviewService` has exactly one caller today; the day it gains a non-session one,
this becomes real disclosure. It is also inconsistent with its own siblings — `anonymization#extract`
and `#anonymize`, same URL prefix, same `{fileId}`, **both call `verifyFileAccess()`.**

### 🔑🔥 It could not get the positive control — and found a STRONGER one
"B fetches their own file, 200 with content" was **unobtainable**, because
**`anonymizeEmlStructured` does not exist in OpenRegister on ANY branch** (verified with a positive
control: `getFileById` *is* found by the identical query). **Every call 422s for everyone.**
Instead it used the fact that `renderOriginalPreview()` **resolves the file first and checks for the
OR API second**, so the two error strings separate the two steps — then ran an **A/B/A differential on
one user, one fileId**: grant a share → resolution succeeds; remove it → fails again. **That proves the
gate is precisely mount/share visibility**, and a 404-vs-422 row proves it is not an existence oracle.
🔑 *When the obvious control is unavailable, a differential on a single subject can be stronger than
the control you wanted.*

### ❌ Correction to a figure I repeated to several agents
I told multiple agents docudesk's bind-mounted checkout was **"67 commits behind / 4 ahead"** of
`development`. **It did not reproduce: it is 2 behind / 0 ahead** — and, decisively,
**`git diff origin/development --` is EMPTY for both files probed.** The probed bytes *were*
`development`'s bytes. 🔑 **A commit-count is a weaker claim than a diff of the files you actually
care about.**

⚠️ **Also found: the endpoint is DEAD end-to-end** — `fileViewerService.js:82` points the file viewer
at it, and it always 422s because the OR API it needs does not exist.
✅ **Negative control on the new tests**: remove the guard call and nothing else — **3 of 5 fail**
(401→422, 404→422 ×2); restored, 5/5. Both probe users deleted, test share deleted, **no admin app
password created.**
⚠️ It also restarted `nextcloud` and `conduction-postgres`, which had **exited 127 during the disk-full
incident** — the shared dev instance had been down.

## 🔴🔥🔥 pipelinq: the ISSUE'S OWN RECOMMENDATION would have deleted live code

**#764 says `WalkInQueueService::createTicket` is "redundant, not missing"**
because the Vue panel writes straight to OpenRegister. Measured: the panel
contains **exactly two HTTP calls — one `GET`, one `PUT`. There is NO POST
anywhere**, and nothing else creates a `walkInTicket`. It is the **only correct
constructor for a live schema** and the only caller of
`computeEstimatedReadyAt()`.
The agent also **retracted its own "clean delete" verdict** on
`CalendarSyncService` after a wider grep found a **live spec requirement with no
other implementation**.
🔑🔥 **Net: none of the 7 is safe to delete — six are wiring gaps, one is
genuinely redundant.** A filed issue's recommendation is a claim, not a
conclusion. See also [[my-own-measurements-outran-their-evidence]].
⚠️ Filed .github**#342**: **gate-6 has NO exclusion mechanism at all**, so a
documented retention decision **cannot be expressed** — unlike its sibling
gate-57.

## 🔴 openregister: 2 of 6 IDOR findings were REAL — a credentialed arbitrary read
`FederatedConfigController::discover`/`fetch` handed a **caller-supplied target**
to the GitHub broker, which signs with the caller's store credential (held **by
reference**, secret never exposed) — so an ungated `fetch(repo, path)` was an
**arbitrary CREDENTIALED GitHub read for exactly the callers `install()`
refuses.** Now gated on `canInstall`.
✅ The other **4 were correctly exempted**: enforced at the **mapper**, failing
**closed** (`1 = 0`), returning **404 not 403** deliberately so it cannot become
an existence oracle — **and the exemption is pinned by a test that goes red if
either filter call is removed.** That is what an honest exemption looks like.
⚠️ **openregister#2417**: `MappingService::invalidateMappingCache()` is the same
unenforced-invariant defect, **still live on a DISTRIBUTED cache** — and
**gate-57 cannot see it because `invalidate` is not in `WRITE_VERB_PREFIXES`.**
Also `Application.php` imports ~15 classes from a namespace **that does not
exist**.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (25)

- [[deep-review-findings-2026-05-27]]: 2026-05-27 deep team-reviewer (Opus) pass on 4 core apps — ~9 critical logic/security findings the mechanical gates missed
- [[schema-delete-cascade-2026-07-12]]: Deleting a schema with objects was broken 4 ways. Cascade shipped (or#347 + ncvue#185, beta.196). Found: dropTable() NEVER worked; the SchemaMapper guard was dead; check:strict can't fail.
- [[a-permission-declared-in-two-places-and-read-in-only-one]]: dossiq's manifest declares permission on both menu entries and page entries; only the menu half was ever read, so four admin-only pages were served to any account that typed the URL
- [[a-validator-that-passes-scalars-turns-a-blocking-rule-into-an-open-door]]: FlowExpression::isValid() returns TRUE for any non-array, so a rule written as a string passes save-time validation and then evaluates truthy, authorizing everything it was written to block
- [[a-week-hours-endpoint-scoped-as-the-caller-filtered-nothing]]: humaniq GET /api/time-entries/week (PR #690) claimed to scope as the caller but TimeEntry has no authorization block, so any signed-in tenant user could read everyone's hours on any object; the fix is a host-object read check, and a 500-row cap silently undercounted weeks.
- [[a-write-without-a-session-is-refused-by-openregister-and-the-endpoint-still-answers-success]]: Public webhooks, portals and background jobs that save to OpenRegister with no logged-in user are refused as Anonymous, and the endpoint still answers 200/202 or a misleading 401: measured across integriq, pipelinq and dossiq in Oct 2026.
- [[an-unregistered-timedjob-never-runs]]: A TimedJob class missing from info.xml background-jobs and never added anywhere is dead code; dossiq's appointment reminders were never sent (Sep 2026)
- [[broken-code-is-load-bearing-for-security]]: 2026-08-11 — three apps independently: a crash or dead predicate was the ONLY thing denying access, so repairing it converts a dead endpoint into a live IDOR
- [[conflict-of-interest-endpoints-are-idor-and-gate7-passed]]: decidesk's conflict-of-interest endpoints take an arbitrary id from any authenticated user with no per-object check — and gate-7 no-admin-idor reported PASS on the same diff
- [[declared-config-enforced-nowhere]]: A config field can be declared in the schema, documented, echoed by the API and enforced NOWHERE — grep for who READS it, then set it to the restrictive value and watch the request succeed
- [[export-ignore-hides-workflows-from-supply-chain-scanners]]: A `.github export-ignore` line in .gitattributes makes OpenSSF Scorecard see no workflows, because it reads the repo through GitHub's tarball, which honours export-ignore
- [[failsoft-catch-hid-100pct-failure-and-unmerged-fix]]: Two fleet-wide bugs firing on EVERY OpenRegister object write (2026-07-29) — OR metrics never recorded once because a fail-soft catch hid a 100% insert failure, and an openconnector fix that existed only on a stale local branch and was never merged.
- [[integriq-callservice-drops-the-success-body-and-a-replay-cache-without-isavailable-is-a-no-op]]: integriq CallService::call() dropped the response body on success, so broker publishes that were not routed read as delivered; a JWT replay check on a distributed cache without isAvailable() does nothing without memcache
- [[moving-code-into-a-strict-types-file-changes-its-behaviour]]: Extracting a method from a PHP file WITHOUT declare(strict_types=1) into a collaborator WITH it turns silent coercion into TypeError; green suites and phpstan miss it
- [[nextcloud-vue-manifest-deltas-were-silently-ignored-before-2-79]]: Before nextcloud-vue 2.79.0 every app's manifest delta was silently dropped: the compiled validator required ajv runtime helpers that the consumer's webpack tree-shook away, it threw 'f is not a function', and useAppManifest swallowed that and kept the bundled manifest
- [[openbuild-app-icon-serving-dark-route-shadow]]: OpenBuild dark app icons never resolved: /icons/{slug}.svg route shadowed /icons/{slug}-dark.svg (greedy {slug} captured the -dark suffix). Fixed by registering the dark route FIRST.
- [[openbuild-v2-channels-parsed-then-discarded]]: OpenBuild app-repo v2 — publish/fetch/parse all carry the four channels, but BOTH install paths read only slug+manifest and discard them; 4th instance of one-half-of-a-round-trip
- [[or-dead-ci-gates-hid-17-real-bugs-2026-07-26]]: OpenRegister CI-red remediation 2026-07-26 — making long-dead CI gates actually run surfaced ~17 real bugs; the sabre/xml warm-vendor reproduction trap; integration collections aren't hermetic
- [[or-destruction-execution-green-but-dead]]: OR DestructionService::executeDestruction() fatals on an unknown named parameter; the \\Error escapes catch(\\Exception) — or#2021
- [[rbac-false-resolver-inherited-by-controllers]]: A resolver that loads with _rbac false for the ENGINE is inherited by every controller that calls it — OR flow retry() was an open IDOR for exactly this reason
- [[seven-locales-serve-another-language]]: gate-103 locale-duplication is red across the fleet because groups of locale files are byte-identical, so choosing Serbian or Czech serves Croatian
- [[swc-sbom-stale-config-and-magic-drop-and-e2e-gotchas]]: SBOM #385 live-e2e — 2 green-but-dead defects (stale voorzieningen_config, provenance on wrong schema→magic mapper drops it) + 4 softwarecatalog e2e-harness gotchas
- [[three-copied-ssrf-guards-all-let-ipv4-mapped-ipv6-loopback-through]]: dossiq had three drifted copies of its outbound-URL SSRF guard and all three passed https://[::ffff:127.0.0.1]/, 0.0.0.0/8 and ::; pin every copy's refusal cases before merging them into one guard
- [[views-list-returns-every-private-view-to-administrator-group-members]]: openregister's views list added every view an administrator can reach, so any user in the Nextcloud admin group saw other users' private views as 'shared with me' with write access.
- [[woo-orphaned-capability-and-resolve-sentinel-drift]]: OpenCatalogi /woo was green-but-dead because the whole WOO capability was orphaned (no schemas, no config keys, unbacked @resolve sentinels) — fixed oc#766 + a parity test that makes the drift class a build failure

<!-- MEMBERS:END -->
