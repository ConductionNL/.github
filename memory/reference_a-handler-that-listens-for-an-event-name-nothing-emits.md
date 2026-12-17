---
name: a-handler-that-listens-for-an-event-name-nothing-emits
description: "learniq 2026-09-25: AttendanceFlagCreationHandler waits for ObjectTransitionedEvent(to: 'threshold-crossed'); OpenRegister dispatches that event only from TransitionEngine for NAMED lifecycle transitions, and AttendanceThreshold declares no calculation and no such transition. The Leerplicht 16-uur detection the attendance spec calls shipped has never fired. The docblock cites a precedent (Regulation.ragStatus) that does not exist."
metadata:
  node_type: memory
  type: reference
  originSessionId: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f
  modified: 2026-09-25T13:23:37.620Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

**What happened.** During the learniq competitor round the baseline read found `lib/Lifecycle/AttendanceFlagCreationHandler.php` listening for `ObjectTransitionedEvent` with `to = 'threshold-crossed'`, described in its docblock as "the same mechanism as Regulation.ragStatus". I grepped OpenRegister: `new ObjectTransitionedEvent` appears once, in `lib/Service/Lifecycle/TransitionEngine.php`, fired for a named transition of a declared lifecycle. `AttendanceThreshold` declares `x-openregister-calculations: {}` and a lifecycle with `activate / archive / reactivate` only. The `thresholdCrossed` notification reads a property (`unexcusedLesuren`) no calculation writes. Nothing can ever emit the event, so no `AttendanceFlag` is ever created and no verzuimloket job is ever queued. The spec `openspec/specs/attendance/spec.md` says the rule MUST fire and its scenarios are `@e2e exclude` "pure backend".

**Why it matters.** This is the statutory heart of a Dutch LVS (Leerplichtwet art. 21a) and it reads as done in the spec, the schema, the handler and the docs. It is the same class as [[a-guard-with-a-full-test-suite-and-no-call-site]] and [[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]], with a new tell: **a docblock that names a precedent is a claim, grep for the precedent.** Related: [[a-custom-page-naming-an-unregistered-component-renders-as-an-empty-buildiq-page]] (same app, same day, same shape).

**How to apply.** For every listener: `git grep "new <EventClass>"` in the emitting repo and check the emitted discriminator (`to`, `event`, `type`) can equal the value the listener tests. For every `x-openregister-notifications` or calculation-driven trigger: confirm the schema actually declares the calculation. Rate such a capability `partial (never fires)`, and file it as tier D (defect) not as a competitor finding. Fix shape: a declared calculation plus a real lifecycle transition, or OpenRegister's `lifecycle-auto-transitions` change once it ships.
