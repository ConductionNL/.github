---
name: hub_tests-doubles-and-fixtures
description: "Mocks, stubs, fakes, polyfills, hand-built fixtures and leaked global state that make a unit or integration test validate a stand-in instead of the real code"
metadata:
  type: reference
  node_type: hub
  hub: hub_tests-that-cannot-fail
  visibility: public
---
# Doubles, fixtures and state that test a stand-in

**Belongs here:** a test that was green because a stub, mock, fake event, polyfill, hand-written fixture or leaked process state differed from what production does.

**Not here:** browser/Playwright traps → [[hub_tests-e2e-playwright]]; suites or files that never ran → [[hub_tests-runs-that-never-ran]]; assertions or mutation checks that cannot fail → [[hub_tests-assertions-and-mutation-checks]]

## From the MEMORY.md index (moved 2026-10-15)
- 🔴**`simplexml_load_file()` RETURNS FALSE INSIDE A BOOTED NEXTCLOUD** (4× in 4 days: info.xml tests green locally, red in CI) → [simplexml-in-nc](reference_simplexml-load-file-fails-inside-nextcloud.md). 🔑`simplexml_load_string(file_get_contents())`.

## Stubs and doubles that differ from the real class

- 🔴🔥**A STUB'S PARAMETER *NAMES* ARE THE CONTRACT WHEN CALLERS USE NAMED ARGS** → [stub-param-names](reference_a-stubs-parameter-names-are-a-contract.md).

- 🔴🔥**MOVING A CLASS INTO A NAMESPACE THE SOURCE APP STUBS MAKES ITS TESTS VALIDATE A FAKE** → [stub-swallows-the-move](reference_moving-a-class-out-of-an-app-that-stubs-its-new-namespace.md).

- 🔴🔥**dossiq's TESTS RESOLVE OpenRegister CLASSES TO LOCAL STUBS, AND A STUB HAS NO `__call`**: `setType()` fataled in tests while valid in production → [stub-no-call](reference_a-test-stub-without-__call-answers-only-what-it-declares.md). 🔑probe with `tests/bootstrap.php`, NOT `vendor/autoload.php`.

- 🔴🔥**`addMethods()` MOCKS A METHOD THE CLASS DOES NOT HAVE** — 6 endpoints fataled, suite green → [addmethods](reference_addmethods-invents-the-method-so-the-test-cannot-fail.md). 🔑`onlyMethods` fails loudly; ⚠️`catch (\Exception)` cannot catch a PHP `Error`.

- 🔴🔥**`addMethods(['find'])` CREATES THE METHOD ON THE DOUBLE**, so 24 green tests covered an unlink that 500s in production (QBMapper has no `find`) → [addmethods-lie](reference_a-double-that-adds-a-method-the-real-class-lacks-can-only-pass.md). 🔑`onlyMethods` refuses; only a LIVE call found it.

### Added 2026-10-05: a test stub WIDER than the real class is green locally and red in CI

opencatalogi #1735 went red with **20 errors, every one in the test classes the branch added**, and
none was a product defect. `MethodCannotBeConfiguredException: Trying to configure method "getId"
which cannot be configured because it does not exist`.

`OCA\OpenRegister\Db\Schema` declares **zero** `getId` (verified: `grep -c 'function getId'` = 0). It
extends `OCP\AppFramework\Db\Entity`, whose getters are magic through `__call`, and PHPUnit cannot
configure a magic method. But `tests/Stubs/OpenRegister/Db/Schema.php` declared `getId()` as a REAL
method, so `createMock(Schema::class)->method('getId')` succeeded locally and failed in CI. The lane
had ADDED that stub method deliberately, to make its local mock work.

🔑 **A stub stands in for a class; a stub wider than that class is a test that cannot fail locally and
cannot pass in CI.** When a mock error names a method, check whether the real class declares it
(`grep -c 'function <name>'` in the REAL app) before touching the stub.

The repo already knew this twice over, which is the part worth remembering: `SettingsServiceTest`
carries the comment *"`getId()` is a magic Entity accessor, so PHPUnit refuses to configure it on a
mock"* and sets the id by reflection, and `RegisterSchemaLinkServiceTest::environmentAwareDouble()`
splits a method list by `method_exists` at run time (`onlyMethods` for what the class declares,
`addMethods` for what it resolves magically). The fix was to use that existing helper. **Grep the test
suite for an existing helper before inventing a stub method.**

Proved with a three-way control over the same 59 tests, one variable each:

| stub | mocks | result |
|---|---|---|
| declares `getId` | original | OK 59 |
| lacks `getId` (CI shape) | original | **19 errors, reproducing CI** |
| lacks `getId` (CI shape) | `environmentAwareDouble` | OK 59 |
| declares `getId` | `environmentAwareDouble` | OK 59 |

Neighbour from the same PR: [[phpunit-discards-coverage-for-a-test-that-touches-an-unlisted-class]].

#### The same divergence runs BOTH ways: a stub LOOSER than the class also lies (same PR, 05 Oct)

**Again on 1 Nov (decidiq #1859, a security fix):** the tests mocked OpenRegister `ObjectService::find()` with `willReturn(null)` for an unknown id, but the real one THROWS `DoesNotExistException`. A new `catch (Throwable)` therefore turned every unknown id into internal_error in production. So the fix meant to hide which meetings exist still revealed it, and its tests were green. Reviewer RW6 caught it by probing with a double that throws like OR. 🔑 Mock OR lookups the way OR fails (throw `DoesNotExistException`), and catch it before `Throwable`.

With the 20 `getId` errors fixed, one error was left, and it was the mirror image.
`SchemaMapper::find()` in the real OpenRegister declares a **non-nullable** `Schema` and **throws**
`DoesNotExistException` when the schema is absent. The local stub widens it to `?Schema` and returns
null. So a test could make `find()` answer null, which passed here and CI refused outright:
`IncompatibleReturnValueException: Method find may not return value of type null`.

**The test was asserting a path production cannot take, and that hid dead production code.**
`WooCategoryRegistry::storedCategories()` guarded `if ($schema === null) { return []; }` as though
that were the handler for a missing schema. `find()` cannot return null, so the branch could never
run; the real handler is the `catch (\Throwable)` below it. The guard read like the mechanism, which
is what led the test author to mock the impossible. Guard removed, test now throws the real exception,
behaviour unchanged (18 waardelijst members served, logged at debug).

🔑 **Check the REAL signature, in both directions, before mocking:** a stub that declares a method the
class resolves magically, AND a stub that widens a return type the class narrows, both turn a green
local run into a red CI one. `grep -c 'function <name>'` in the real app, and read the return type.
🔑 **A guard against a value the callee cannot return is dead code that reads like a handler.** When a
test mocks an impossible return, suspect the guard, not the test.

### A stub that swallows the prop under test (2026-09-13)

nextcloud-vue's `CnCalendarEventCreate` passed `type="datetime"` to `NcDateTimePickerNative`, which knows `date` / `datetime-local` / `month` / `time`. `datetime` is not an HTML input type, so the browser rendered a plain text box, nothing bound, and every meeting POSTed with a summary alone.

Its unit test stubbed the picker as `props: ['value']` — **the `type` prop was not declared, so the stub could not see the one thing that was wrong** — and then asserted `expect(body.dtstart).toBeDefined()` on a payload the stub had left untouched. Green for months.

🔑 **A stub's prop list is an assertion about what does not matter.** Anything omitted is invisible to every test in the file. When stubbing, forward the props whose values the component is choosing, not just the ones it displays.

The consequence made it worth chasing: a VEVENT with no DTSTART has a NULL `firstoccurence` (so no agenda view shows it) and Sabre's ITip plugin then rejects both DELETE and PUT on it — no client can ever remove it, only a SQL delete. Fixed in nextcloud-vue#1138.

- 🔴**A FAKE SENDER CONSTANT HIDES THE SHAPE THE REAL BROWSER SENDS**: keepiq pop-out green in 6 tests on `POPUP` (no `tab`); a popup window IS a tab, the worker refused it all → [fake-sender](reference_a-fake-sender-constant-hides-the-shape-the-real-browser-sends.md). 🔑a new way of opening a page needs that way's sender in a test, and one live run.

## Fakes and fixtures written from what the caller believes

- 🔴🔥**A MOCK VALIDATES YOUR FIXTURE, NOT YOUR SQL** → [mock-vs-sql](reference_a-mock-validates-your-fixture-not-your-sql.md) · [fake-validates-query](reference_a-fake-validates-the-query-you-wrote.md).

- 🔴🔥**A FAKE WRITTEN FROM THE CALL SITE ENCODES THE CALLER'S BUG**: 5 dossiq deletes 500'd under a green suite → [fake-agrees-with-caller](reference_a-fake-that-agrees-with-the-caller-cannot-fail.md).

### 2026-09-05 — the fixture and the guard agreed on a payload reality never emits
OpenRegister's object lock **has never blocked a write**: `SaveObject` read `$lockData['userId']` while `ObjectEntity::lock()` writes the key as `user`, so the owner was always null and the guard never fired. It survived because **three test files hand-wrote `setLocked(['userId' => …])`** — a shape the production writer has never produced — and asserted against a guard reading that same phantom key. Test and guard agreed with each other about something reality does not do. One test went further and asserted that a payload meaning "locked forever by nobody" was passable; another asserted only a return value, behind a comment claiming the payload "may not actually be set".

🔑 **Build fixtures through the production writer, never by hand-assembling the stored shape.** A hand-written fixture encodes what the author believed the writer does; if that belief is wrong, the test proves the belief rather than the code — and the two stay wrong together indefinitely.
🔑 Grep tests for literal storage payloads (`setLocked([`, `setX(['key' =>`) as a defect smell in its own right.

- 🔴🔥**A BUG BETWEEN TWO COMPONENTS PASSES BOTH UNIT TESTS**: every export ZIP was born 22.5M seconds expired (deterministic mtime vs mtime-based purge); the cleanup test hand-set mtimes so it could never see it → [between-components](reference_a-bug-that-lives-between-two-components-passes-both-unit-tests.md). 🔑fix the side whose value is decorative. (moved from MEMORY.md 2026-10-06)

- 🔴🔥**A LISTENER TEST THAT FAKES THE EVENT HIDES A WRONG ACCESSOR**: learniq#984 called `getObject()` on an event that has `getNewObject()`; gate green, EVERY object update on the instance 500ed for hours → [fake-event](reference_a-listener-test-that-fakes-the-event-hides-a-wrong-accessor.md). 🔑construct the REAL event class; one live update before hand-back. (moved from MEMORY.md 2026-10-08)

- 🔴🔥**A HANDLER LISTENING FOR AN EVENT NAME NOTHING EMITS**: learniq's Leerplicht 16-uur flag never fired; the docblock cited a precedent that does not exist → [event-nothing-emits](reference_a-handler-that-listens-for-an-event-name-nothing-emits.md). 🔑`git grep "new <Event>"` in the EMITTING repo; a docblock precedent is a claim. (moved from MEMORY.md 2026-10-12)

- 🔴🔥**A SERVICE THAT WRITES WHAT ITS OWN SCHEMA REFUSES PASSES ITS UNIT TESTS**: 4 merged, unit-green fixes could never run live (null vs date-time, 70-char config key, wrong field, missing enum value) → [schema-refuses](reference_a-service-that-writes-what-its-own-schema-refuses-passes-its-unit-tests.md). 🔑validate the REAL payload against the REAL schema fragment; live-check after merge. (moved from MEMORY.md 2026-10-13)

## Layers the unit test never passes through

### 2026-09-05 — two defects only a real database could show
The same work's release sweep looked correct and passed its mocks. On a real Postgres rig it turned out the orphan query built `orX()` over a `createFunction()`, which PostgreSQL rejects — *"argument of OR must be type boolean, not type record"* — and **two separate catches swallowed it**, so the sweep would have released **nothing, on every tick, forever**, with a lock that never frees as the only symptom. A second: the release read passed `includeDeleted: false`, so a soft-deleted object's lock was stranded.

🔑 Neither is visible to a mocked mapper: one is dialect-level SQL semantics, the other a default argument. For anything that sweeps, reaps or releases, **a rig run is not optional** — and the failure mode to look for is the silent no-op, not the exception.

### 🔴🔥 A POLYFILL IN `tests/bootstrap.php` HID A FATAL **AND** A WRONG ANSWER, FOR YEARS

2026-09-09, dossiq. Two services called PHP's `easter_date()`. `ext-calendar` is
**not installed** on the dev box, in the nextcloud container, or in the fleet
image, and `composer.json` never required it. So an ordinary Tuesday threw
`Call to undefined function easter_date()` in production.

Nothing ever caught it, because **`tests/bootstrap.php` defined a polyfill**. The
suite ran against a function production did not have.

🔑 **And it hid a second, independent bug at the same time.** Real `easter_date()`
returns a fixed CEST-midnight timestamp, so `date('Y-m-d', easter_date($y))`
reads **one day early** under `date.timezone=UTC`, which is the container
default. The polyfill used `gmmktime()` and therefore read *correctly*. So the
tests were green, production crashed where the extension was absent, and returned
the wrong weekday where it was present.

⚠️ **A polyfill in a test bootstrap is a fake that cannot fail**, and it is worse
than an ordinary one: it does not merely stub a dependency, it silently makes the
suite a test of a DIFFERENT program. Grep `tests/bootstrap.php` for
`function_exists(` before trusting any suite that touches an optional extension.

🔑 The fix that survives: a **behaviour test alone was not enough**, because the
dev box happens to have the extension, so a return to `easter_date()` would still
pass locally. It needs a tokenising guard over `lib/` plus a `composer.json`
assertion, and a run under an interpreter built without the extension. That run
exits 0 on the fix and 255 on the old code.

⚠️ Five implementations of the same rule existed, giving **four different
answers**; two crashed, one omitted Good Friday via an offset running the wrong
way from Easter, one had no holidays at all. Duplication is what let each one be
wrong differently. → [[a-guard-test-must-be-mutation-checked]]

- 🔴🔥**NEXTCLOUD'S OCSMiddleware TURNS A 403 FROM AN OCSController INTO HTTP 200**: keepiq refusals (key proof, share, policy) read as success in the browser while every unit test passed → [ocs-403-200](reference_ocs-middleware-turns-a-403-into-http-200.md). 🔑refuse with 428 + `error`; assert through the real middleware. (moved from MEMORY.md 2026-10-12)

## Leaked and shared state

Moved out of MEMORY.md 2026-08-28 to keep the index under its load limit. The
headline entries stay in the index; these are the rest. Every one is a test that
reported success over a real defect.

- 🔴🔥**THREE RUNS OVER IDENTICAL CODE GAVE THREE ANSWERS — leaked state set the BASELINE** → [inherited-state](reference_a-test-that-inherits-state-instead-of-establishing-it.md).

### A test that CLEARS GLOBAL STATE disarms every test after it (2026-09-20)

openregister, found while fixing BPMN validation (#3999, #4001). The most
expensive one yet, because the disarmed tests were the ones written to catch the
bug that shipped.

`ElementMappingValidatorTest::testTheCatalogueReadsUnderNextcloudsNullEntityResolver`
borrowed libxml's entity loader and restored the wrong thing:

```php
$previous = libxml_set_external_entity_loader(static fn () => null);
if (is_callable($previous) === false) { $previous = null; }  // SETTER returns bool <8.4
libxml_set_external_entity_loader($previous);                 // => CLEARS it
```

Nextcloud installs `libxml_set_external_entity_loader(fn () => null)` at
`lib/base.php`. Clearing it removed that guard **for the rest of the PHP process**.
`tests/Unit/Controller` runs before `tests/Unit/Service`, so only the 2 Controller
tests met the real guard; the **16 BPMN tests after it did not, and passed**. BPMN
import/export were dead on every real instance the whole time.

Proven with a control rather than argued:
```
after NC bootstrap:  blocked=true
after OLD restore:   blocked=false   <- the leak
after NEW restore:   blocked=true
```

🔑 **Three transferable rules:**

1. **The SETTER's return value is not the previous value.** `libxml_set_external_entity_loader`
   returns a bool below 8.4. Use `libxml_get_external_entity_loader()` — and note it is
   **present on PHP 8.3.6**, so the usual "8.4 only" fallback is both wrong and needless.
2. **Restoring to "clean" is not restoring.** The process is not bare, it is Nextcloud's.
   Where the previous value is unreadable, PROBE THE BEHAVIOUR and leave a process that
   was refusing local reads still refusing them.
3. **Make the test assert its own cleanup.** Record the state before, require the same
   answer after. Under the old logic that assertion fails, which is what makes it a guard
   and not a comment. Any test that mutates process-global state (entity loaders,
   `set_error_handler`, `putenv`, static registries, `date_default_timezone_set`) needs this.

Test ORDER is the tell: when a failure appears only in some cells, or only when a file
runs alone, suspect leaked global state before suspecting the test.

- 🔴🔥**THE TABLES PHPUNIT SUITE DELETES EVERY `tables_*` ROW OF THE DB IT RUNS AGAINST** (green, then 404s on your own data) → [tables-suite-wipes](reference_the-tables-unit-suite-wipes-the-database-it-runs-against.md). 🔑throwaway instance only.

<!-- MEMBERS:BEGIN generated by tools/memory_graph.py members, do not edit -->

## Members (38)

- [[no-mock-fixes-real-functionality]]: Don't make failing tests pass by editing mocks/stubs; fix real functionality or assert real component behavior
- [[tests-never-depend-on-todays-date]]: Ruben 6 Nov 2026 - a test or golden must never depend on the current date; inject a clock or use fixed dates, a golden may not record today
- [[a-bug-that-lives-between-two-components-passes-both-unit-tests]]: Two components each correct alone can be catastrophically wrong together, and every unit test stays green because neither test looks at the seam.
- [[a-double-that-adds-a-method-the-real-class-lacks-can-only-pass]]: PHPUnit's getMockBuilder()->addMethods(['find']) CREATES the method on the double, so every test of a service calling ContactLinkMapper::find() passed while the real QBMapper subclass had no find() and every unlink answered 500 in production. onlyMethods() fails loudly instead. Found live on OpenRegister 2.1.16 while verifying dossiq's people surface; fixed in openregister#3693
- [[a-fake-sender-constant-hides-the-shape-the-real-browser-sends]]: keepiq extension pop-out passed 6 unit tests on a fake POPUP sender without `tab`; the real popped-out window is a tab and the worker refused every message
- [[a-fake-that-agrees-with-the-caller-cannot-fail]]: A hand-written test fake whose signature was copied from the calling code, not the real callee, accepts the caller's bug as correct; five dossiq deletes 500'd for months under a green suite.
- [[a-fake-validates-the-query-you-wrote]]: A test double answers whatever shape you ask for, so a filter naming a field the real store does not have passes its tests and returns nothing in production
- [[a-golden-recorded-in-local-time-fails-in-utc-ci]]: A golden/snapshot test that records local dates on this Europe/Amsterdam box goes red in UTC CI (one hour off); pin TZ=UTC in the spec and run it under both zones before pushing
- [[a-golden-that-records-default-args-breaks-on-a-dependency-bump]]: Golden/characterization tests that record a collaborator call with all its DEFAULT parameters (via reflection) go red in CI when the dependency adds a parameter; record only the passed args, by name.
- [[a-golden-with-a-stand-in-cannot-see-what-the-real-component-renders]]: A Vue golden that mocks the shared component with a plain stand-in passes while the real component changes what users see; replacing hand-built tables with CnDataTable cut text at 100 chars, stopped wrapping and added dashes, and six PRs went green
- [[a-handler-that-listens-for-an-event-name-nothing-emits]]: learniq 2026-09-25: AttendanceFlagCreationHandler waits for ObjectTransitionedEvent(to: 'threshold-crossed'); OpenRegister dispatches that event only from TransitionEngine for NAMED lifecycle transitions, and AttendanceThreshold declares no calculation and no such transition. The Leerplicht 16-uur detection the attendance spec calls shipped has never fired. The docblock cites a precedent (Regulation.ragStatus) that does not exist.
- [[a-lifecycle-guard-test-must-resolve-the-guard-through-the-platform-registry]]: 49 of learniq's 52 lifecycle guards had green unit tests yet did not implement OpenRegister's LifecycleGuardInterface, so every guarded transition failed at runtime; test guards by walking the register through the platform registry
- [[a-listener-test-that-fakes-the-event-hides-a-wrong-accessor]]: learniq#984 shipped a listener calling getObject() on an OpenRegister event that has getNewObject(); its unit test faked the event, so every object update on a live instance returned 500 until learniq#1046
- [[a-mock-callback-gets-positional-args-even-for-named-calls]]: PHPUnit willReturnCallback() receives the call's arguments positionally even when the code calls with named arguments, so $args['schema'] is undefined and a golden test silently records nulls
- [[a-mock-source-never-reaches-guzzle-so-an-array-body-hides]]: Two outbound transports passed an array as Guzzle's body option and every real send failed, while tests and demos passed because the mock source or gateway never makes an HTTP request (openregister#4408, integriq#2574).
- [[a-mock-validates-your-fixture-not-your-sql]]: A mocked result set returns whatever key the test wrote, so unit tests cannot see a wrong column name — my repair step queried `id` on a shard table whose PK is `_id` and reported \"rewrote 0 rows\" as success.
- [[a-mocked-database-hides-a-required-column]]: launchpad's importer never set created_at/updated_at, so every insert failed and was reported as 'skipped'; CI's PHPUnit ran in stub mode, so the one real-database test SKIPPED there and nothing noticed
- [[a-rename-pr-breaks-test-stubs-a-static-check-cannot-see]]: Fleet "names only" PRs passed php -l and name-exists checks yet 3 of 7 broke their own tests; stub namespaces and bootstrap paths need a real run against the branch plus a control
- [[a-service-that-writes-what-its-own-schema-refuses-passes-its-unit-tests]]: Live pass 28 Sep 2026 found four merged, unit-green fixes that could never run: each service wrote a payload its own register schema rejects (null where date-time, a 70-char config key, a field the schema does not have, an enum value that does not exist)
- [[a-stub-whose-path-and-namespace-disagree-never-loads]]: A PSR-4 test stub filed at a path that does not match its namespace never loads, so every test needing it dies on \"class not found\" — and the stub's presence makes it look covered.
- [[a-stubs-parameter-names-are-a-contract]]: when callers use PHP named arguments, a test stub whose PARAMETER NAMES differ from the real class passes every local test and fails only in CI, where the real app is installed
- [[a-test-stub-without-__call-answers-only-what-it-declares]]: dossiq's tests resolve OpenRegister classes to local stubs; a stub that omits a field the real class has fails loudly in tests and works in production, so the test can never reach the code.
- [[a-test-that-inherits-state-instead-of-establishing-it]]: Three e2e runs over IDENTICAL code gave three different answers — a leaked grant decided the refusal baseline, and a dead fixture uid wore the guard's own refusal message.
- [[a-vitest-spec-mounting-nc-vue-2-158-dashboard-page-needs-password-confirmation-mocked]]: Since @conduction/nextcloud-vue 2.158.0 the dashboard page imports useAppInstaller, which imports @nextcloud/password-confirmation and a dialog stylesheet the vitest runner cannot load, so any app spec mounting that page fails to load unless it mocks the package.
- [[addmethods-invents-the-method-so-the-test-cannot-fail]]: PHPUnit's addMethods() mocks a method the class DOES NOT HAVE. Four archival test files used it to stub findByUuid on a mapper without that method, so the suite was green while every production call raised Call to undefined method.
- [[an-android-test-apk-always-sees-the-app-it-instruments]]: Android package-visibility filtering never applies between a test APK and the app it instruments, so an autofill test passed without QUERY_ALL_PACKAGES; only a separate plain app proved the permission is needed
- [[fixture-shaped-like-the-code-cannot-catch-shape-drift]]: A hand-written test fixture written in the shape the implementation assumes only proves the code agrees with itself — it cannot detect a mismatch with the real producer
- [[moving-a-class-out-of-an-app-that-stubs-its-new-namespace]]: Relocating classes from hermiq to OpenRegister silently resolved them to tests/Stubs — 15 test classes would have validated a fake while reporting green; plus two files that needed imports nothing would have flagged
- [[mutation-copy-loads-the-original-class]]: Mutating a container-local COPY of a Nextcloud app and running phpunit there loads the ORIGINAL class — the autoloader binds the namespace to the installed app id, so the mutation test reports GREEN having measured nothing
- [[nc-l10n-placeholder-params-and-fake-drift]]: IL10N::t() with %1$s placeholders but no parameter array throws ValueError at cast time — and naive IL10N test fakes hide it completely
- [[nc33-expanded-iresult-mock-pins-suite]]: NC33 EXPANDED OCP\\DB\\IResult from 6 methods to 13. A test mock implementing it is valid on NC32 and a FATAL on NC33 — so an incomplete mock silently CAPS the whole suite at NC<=32, and nothing says so because the matrix never asks for 33.
- [[nc35-typed-ocp-interfaces-break-fakes-the-vendored-ocp-accepts]]: On Nextcloud stable35 ISchemaWrapper returns ITable and QBMapper calls IResult::fetchAssociative, so test fakes that pass against the untyped vendored nextcloud/ocp fail in the stable35 CI cell
- [[nextcloud-interfaces-gained-types-in-nc35]]: Some Nextcloud interfaces changed between 32-34 and 35 (ICache params typed only in 35, IRegistrationContext gained a method in 35), so a test double written against one version is a fatal error on the other and every PHPUnit cell dies before running a test
- [[ocs-middleware-turns-a-403-into-http-200]]: Nextcloud's OCSMiddleware rewrites a 401/403 returned by an OCSController into HTTP 200 with an OCS envelope, so the browser reads a refusal as success; 428 survives.
- [[talk-reaction-payload-hybrid-shape-never-worked]]: hermiq Talk approval reactions were 100% inert — the payload was read from two different spreed shapes at once, and the unit fixture encoded the same hybrid so the bugs cancelled out
- [[test-doubles-pinned-to-a-signature-that-moved]]: 18 tests across 2 apps were red because their doubles pinned a signature or a lookup that moved — and every failure named the production subject instead. The four shapes, and the one that reported a security hole that did not exist.
- [[tests-that-read-the-process-clock-flip-when-amsterdam-passes-midnight]]: dossiq date code reasons in Europe/Amsterdam while CI runs date.timezone=UTC, so tests building fixtures from new DateTimeImmutable('today') go red between 22:00Z and midnight UTC; fix with an injected clock
- [[the-tables-unit-suite-wipes-the-database-it-runs-against]]: Running nextcloud/tables' full PHPUnit suite inside a live instance container deleted every tables_* row of that instance; the DatabaseTestCase cleans up by deleting whole tables.

<!-- MEMBERS:END -->
