---
name: a-double-that-adds-a-method-the-real-class-lacks-can-only-pass
description: "PHPUnit's getMockBuilder()->addMethods(['find']) CREATES the method on the double, so every test of a service calling ContactLinkMapper::find() passed while the real QBMapper subclass had no find() and every unlink answered 500 in production. onlyMethods() fails loudly instead. Found live on OpenRegister 2.1.16 while verifying dossiq's people surface; fixed in openregister#3693"
metadata:
  type: reference
  node_type: memory
  originSessionId: ed8de7fd-8775-4fc4-a96a-4bed77928131
  modified: 2026-09-13T19:19:41.123Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

Learned 2026-09-13, on OpenRegister's contact links.

**The shape.** `ContactService::unlinkContact()`, `updateRole()` and the
controller's legacy id path all call `$this->contactLinkMapper->find($id)`.
`OCP\AppFramework\Db\QBMapper` has no `find()`, and `ContactLinkMapper` never
declared one, so the whole unlink path answered
`Call to undefined method OCA\OpenRegister\Db\ContactLinkMapper::find()`
with a 500, for as long as it had existed. `ContactServiceTest` had 24 green
tests over that path, six of them exercising unlink.

**Why they were green.** The double was built as
`getMockBuilder(ContactLinkMapper::class)->onlyMethods([...])->addMethods(['find'])`.
`addMethods()` exists to stub magic `__call` methods: it CREATES the named
method on the mock. A method the real class lacks therefore exists on the
double, the service calls it happily, and nothing ever consults the real
class. `onlyMethods()` is the opposite: it refuses to double a method the
class does not declare, so the same mistake fails at build time.

**How to apply.** `addMethods()` in a test is a claim that the real class
answers by `__call`; if it does not, the double is a lie. Grep for it when a
mapper or service test is suspiciously green. Where a class is called through
several services, pin the call surface in one test of the class itself
(`method_exists(...)` over the list of methods its callers use) so the
contract fails in one obvious place rather than nowhere.

**The other half: only a live call found it.** Every analyser was clean, the
whole 20,158-test suite passed, and the bug surfaced the first time a person
was actually unlinked through the API on a running instance. When a change
adds a code path that some other app will drive, drive it once by hand
against the instance before calling it done.

**What the sweep found, 2026-09-13/14.** Six live bugs in OpenRegister, each a
production call to a method nothing answers, each kept invisible by an
`addMethods()` double: `ViewUpdatedEvent::getView()` (the class had no
accessors at all), `ConfigurationUpdatedEvent::getConfiguration()`,
`WebhookLog::getWebhookId()` (the column is `webhook`),
`Schema::getTags()`/`getRegister()` (every schema cache write threw),
`Schema::getName()`/`Register::getName()`, `Source::getConfiguration()`.
openregister#3696 fixed them and added `MockedCallSurfaceTest`, which fails
when an `addMethods()` name is not backed by a real property on a class with
`__call`.

And one in dossiq, on an UNAUTHENTICATED endpoint: `$this->request->getContent()`
is **protected** on `OC\AppFramework\Http\Request` and absent from
`OCP\IRequest`, and that class has `__get`, not `__call`. So
`POST /api/public/consultations/{token}` answered 500 for every caller while
its contract test stayed green over a hand-written stub whose `getContent()`
is public (dossiq#2708). `is_callable()` is the right guard, not
`method_exists()`: the latter is true for a protected method, so the
"guarded" call sites throw every time and survive only on their catch.

🔑 **A hand-written stub can lie exactly like `addMethods()`.** Both bugs were
a double that could answer something the real class cannot.

Related: [[hub_tests-that-cannot-fail]],
[[a-registry-mounted-modal-with-an-open-prop-renders-nothing]],
[[the-instrument-answers-about-something-adjacent]].
