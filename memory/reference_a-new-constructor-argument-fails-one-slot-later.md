---
name: a-new-constructor-argument-fails-one-slot-later
description: "Inserting a constructor parameter breaks positional call sites one slot LATER, so the type error names the wrong argument — grep every construction site before changing a signature."
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-27T20:20:46.265Z
  hub: hub_blast-radius
  visibility: public
---

Adding a parameter to a constructor does not fail **where the argument is
missing**. Every later argument shifts by one, and the runtime complains about
whichever value now lands in a slot it does not fit:

    TypeError: SetupController::__construct(): Argument #6 ($demoDataService)
    must be of type OCA\Buildiq\Service\DemoDataService,
    MockObject_SettingsService_f805ce68 given

That reads as "something is wrong with $settings". Nothing is wrong with
$settings. The call site simply never knew about argument 6.

## The rule

**Changing a signature is a blast-radius change. Grep for every construction
site first** — production wiring is usually DI and takes care of itself, so the
sites that break are the TESTS, which construct by hand:

    grep -rn "new <ClassName>" <app>/tests <app>/lib

## Two shapes, two different failures

- **positional** — arguments shift; the error names the NEXT argument. Found in
  buildiq and opencatalogi.
- **named arguments** — nothing shifts, but the new parameter is a missing
  required one (`ArgumentCountError`) unless it has a default. Found in
  shillinq. Named args do NOT make a call site immune.

## Count the matches before replacing

opencatalogi constructed the controller **twice** in one test file. A blind
`replace` would have fixed the first and left the second to fail in CI —
asserting the match count is what caught it:

    n = s.count(old); assert n == 2

Same discipline as every other scripted edit. → [[hub_git-safety]]

## What it cost

Three apps, caught by CI on buildiq across all three NC versions, after the
change had already been pushed to five. Two of the three (shillinq,
opencatalogi) had not yet reported — sweeping all five once buildiq named the
class fixed them before their own CI got there.

Related: [[a-stubs-parameter-names-are-a-contract]] — parameter NAMES
are a contract too, once callers use named arguments.
