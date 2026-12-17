---
name: psalm-reports-no-callers-when-a-class-implements-an-undefined-interface
description: "When a class implements an interface psalm cannot load (a sibling app absent in CI and no stub), psalm cannot analyse the class body and reports methods called inside it as unused; stub the interface instead of deleting the 'dead' code"
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  harvested_from: 2de96f13-c99e-4aeb-a254-c4defcf4624e.md
  visibility: public
---

hermiq, 2026-09-24. `GitHubAwaitLabelNode` implemented three OpenRegister interfaces and threw two OpenRegister exception types, none stubbed. hermiq's `phpstan.neon` records that the CI job does not check out OpenRegister.

- psalm reported **three methods with no callers; all three were called inside the same class.** The class implemented an undefined interface, so psalm skipped its body and never counted the in-class call sites. A gate saying "unused" when it means "unanalysable" invites deleting working code.
- phpstan refused the baseline route ("cannot be ignored, use excludePaths").
- Fix: eight stubs mirrored verbatim from the real source; psalm and phpstan went 8 errors to 0 each. `FlowStop`/`FlowSuspension` stubs must extend `RuntimeException` like the real ones or `@throws` does not type-check.
- Same lesson at buildiq (2026-09-18, #850): psalm's 45 errors were mostly one wiring gap, a stub that existed and was loaded by `tests/bootstrap.php` but never referenced from `psalm.xml`/`phpstan.neon`.

🔑 Before acting on "unused" or a wall of type errors, check every interface and parent the class names resolves for the analyser.
🔑 Keep stubs exactly as wide as the real class: a stub that adds a constant hid a dark leaf from 2102 tests ([[a-stubs-parameter-names-are-a-contract]]).

Related: [[the-wrong-phpunit-bootstrap-manufactures-failures]]
