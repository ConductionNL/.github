---
name: a-listener-test-that-fakes-the-event-hides-a-wrong-accessor
description: learniq#984 shipped a listener calling getObject() on an OpenRegister event that has getNewObject(); its unit test faked the event, so every object update on a live instance returned 500 until learniq#1046
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

On 2026-09-27 the fix lane for learniq#981 merged #984 with `PortfolioEntryOwnershipListener` calling `$event->getObject()` on `ObjectUpdatingEvent`. The real event has `getNewObject()` and `getOldObject()`. The listener runs before every update in the instance, so with learniq enabled EVERY object update and single-object soft delete in EVERY app returned HTTP 500. The full gate run was green: the unit test built its own event double. It was found hours later by an unrelated verification lane whose admin `DELETE` returned 500 (openregister#4078 live check). Filed learniq#1046.

**Why:** a double that carries the method the real class lacks can only pass (same class as `addMethods(['find'])` → [[a-double-that-adds-a-method-the-real-class-lacks-can-only-pass]]). A listener on a platform event is wired by the platform, so the unit test is the only place the accessor is ever checked before production.

**How to apply:** a listener test constructs the REAL event class from the sibling (autoload-dev or a stub with the real method names, never a hand-made double). A lane that adds a listener runs one live update on the instance before hand-back. A "guard/listener with green tests" is a claim until a live call has gone through it: [[a-guard-with-a-full-test-suite-and-no-call-site]], [[a-lifecycle-guard-test-must-resolve-the-guard-through-the-platform-registry]].

- Fixed 27 Sep 2026 in learniq#1048. A `writtenEntity()` helper calls `getNewObject()` on ObjectUpdatingEvent and `getObject()` on ObjectCreatingEvent.
- The new `RegisteredListenersHandleRealEventsTest` captures every pair registered through EventListenerWiring (58 pairs), builds the real event and calls `handle()`; any Error fails. Static analysis had not flagged the original line, so this walk test is the defence.
- Live proof: a PUT that had returned 500 returned 200.
