---
name: moving-a-class-out-of-an-app-that-stubs-its-new-namespace
description: Relocating classes from hermiq to OpenRegister silently resolved them to tests/Stubs — 15 test classes would have validated a fake while reporting green; plus two files that needed imports nothing would have flagged
metadata:
  node_type: memory
  type: reference
  originSessionId: 35cd46ce-4106-4f0c-8d33-7b3d48e3a5f6
  modified: 2026-08-26T09:49:25.070Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

🔴🔥 **MOVING A CLASS INTO A NAMESPACE THE SOURCE APP STUBS MAKES ITS TESTS
VALIDATE A FAKE — AND THEY GO GREEN.**

2026-08-26, ADR-099 §5. Moved the capability grammar (`ToolGrantSet`,
`ToolGrantCodec`, `ToolGrantResolver`, `ToolReachResolver`,
`ToolGrantResolutionException` — ~2,400 lines) from `OCA\Hermiq\Service\Engine`
to `OCA\OpenRegister\Service\Capability`.

hermiq's `tests/bootstrap.php` maps `OCA\OpenRegister\` → `tests/Stubs/`. So the
moment the classes left hermiq, **fifteen test classes** resolved them from the
stub directory instead. The naive completion of that move is to add stubs — at
which point the tests pass, CI is green, and the grammar under test is a
different object from the one that ships.

The repo had **already paid this once, on a three-method facade**:
`tests/Stubs/Service/Mcp/ToolRegistryFacade.php` drifted from the real class by
one method (`describeTools()`) and broke a whole matrix leg. Its own docblock
says so. A 2,400-line stub is that failure with two more zeroes.

**The fix is to point the test bootstrap at the REAL source and refuse to stub.**
A longer PSR-4 prefix (`OCA\OpenRegister\Service\Capability\`) wins over the
blanket stub prefix regardless of registration order, so it cannot be defeated by
reordering. When the source is absent, register nothing: the class is then
genuinely missing and the run fails loudly.

🔑 **BOTH TOPOLOGIES ALREADY PUT THE APPS SIDE BY SIDE.** The quality workflow's
`phpunit` job checks the app out at `server/apps/<name>` and `additional-apps` at
`server/apps/openregister`; the dev tree has `apps-extra/openregister` next to
`apps-extra/hermiq`. So `../openregister/lib/Service/Capability` serves CI and
dev with **no CI change at all**. Check this before proposing a workflow edit.

⚠️ `phpstan.neon` (`scanDirectories`) and `psalm.xml` (`extraFiles`) need the
same pointer. Both were RED on the branch — 63 `UndefinedClass` in psalm, 2 type
errors in phpstan — until pointed at the real source. That redness is how the
missing type resolution got found rather than assumed away. PHPStan aborts with
`Scanned directory ... does not exist` when it is absent, which is the right
loudness.

## 🔑 The trap nothing would have flagged

`FacadeToolInvoker` and `ToolLoop` referenced the moved classes with **no `use`
statement at all** — they shared the namespace, so PHP resolved them for free.

A relocation driven by `grep "use .*ToolGrant"` finds neither. Both would have
shipped referencing classes that no longer exist, and PHP says nothing until the
line executes — a fatal **in the middle of a tool call**, not a failure to load.

Enumerate same-namespace references separately from imports. Every time.

## 🔑 The conservation check

`development`: 1834 tests / 5776 assertions. After the move: 1776 / 5623.
Difference **58 tests / 153 assertions** — exactly what the receiving repo
gained. A relocation that quietly dropped a case shows up here as a mismatch,
never as a failure. Measure both sides.

## Not every test moves

`ToolGrantResolverTest` stayed in hermiq: it builds its catalog from nine of
hermiq's real tool providers, so it is an integration test **against a catalog**,
not a unit test of the grammar. Moving it would have meant rewriting its
fixtures — the one thing a "relocation, not a rewrite" must not do.

## The upgrade edge this opens

A class that used to live in the app can never be missing. Once it lives in
another app, it can. Add it to the app's compatibility repair step
(`CheckOpenRegisterCompatibility`), or a stale instance surfaces the move as a
bare `Class not found` from inside a tool call at whatever hour an agent next
ran, instead of a clear message at upgrade time.

See [[a-stub-never-fires-when-the-real-class-is-cloned]] — same two repos, the
opposite half of the picture: the e2e legs DO get the real class, the phpunit leg
does not.

---

## The general form: dossiq maps the WHOLE OpenRegister namespace to stubs

Measured 2026-08-28. `dossiq/composer.json` carries

```json
"autoload": { "psr-4": { "OCA\\OpenRegister\\": "tests/Stubs/" } }
```

so **every** `OCA\OpenRegister\*` class a dossiq test touches resolves to
`tests/Stubs/`, not to the real app. This is not limited to a class somebody
moved — it is the default for the entire namespace, and it is invisible at the
call site.

🔑 **What that means when writing a dossiq test:**

- A test of dossiq logic that *calls* an OpenRegister collaborator tests dossiq
  against **your own stub's** behaviour. That is fine and often correct — but
  only if the stub does not reimplement the thing under test.
- 🔴 **Never reimplement an OpenRegister RULE in its stub.** I nearly stubbed
  `FlowRunAssignee::mayAnswer()` with a working copy of the authorization rule;
  the dossiq test would then have validated a second implementation against
  itself, drifting from the real one while both suites stayed green. The stub
  now permits everything and says so in its docblock, and the listener takes
  the rule as an **injected** dependency so the test supplies a double whose
  answer it controls. OpenRegister tests the rule; dossiq tests that it OBEYS it.
- ⚠️ **PHPStan sees the stubs too.** A missing stub makes `@throws
  SomeOpenRegisterException` fail as `throws.notThrowable`, and a stub that does
  not `extends RuntimeException` where the real class does produces the same.
  Mirror the real parent AND the real parameter ORDER — `FlowSuspension`'s first
  parameter is `$resumeAt`, not the message, so `new FlowSuspension('waiting')`
  is a TypeError that a lax stub would hide.

