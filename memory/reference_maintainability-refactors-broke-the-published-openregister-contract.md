---
name: maintainability-refactors-broke-the-published-openregister-contract
description: "Parameter-object refactors done for the maintainability score changed openregister's published ObjectServiceInterface; about 860 named-argument calls in 7 fleet apps would fail at runtime, and every green test hid it"
metadata:
  node_type: memory
  type: reference
  hub: hub_blast-radius
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-11-13T22:16:13.187Z
  visibility: public
---

Found 13 Nov 2026 by ARCH4 while fixing dossiq's red tests.

Between 4 and 12 Nov, cloud workers chasing the maintainability score (unit interfacing: fewer parameters) refactored openregister main (#9123, #9764, #9108, #8682). `Contract\ObjectServiceInterface::saveObject()` went from `(array, ?array $extend, $register, $schema, ...)` to `(array, ObjectSaveOptions, ...)`. `find()`, `deleteObject()` and `lockObject()` changed the same way.

The fleet calls these with named arguments (`register:`, `schema:`): shillinq 422, pipelinq 206, dossiq 168, hermiq 159, opencatalogi 39, portaliq 30, launchpad 2. They would throw "Unknown named parameter" at runtime on the next release. Nobody saw it, because:
- openregister's own tests were green;
- the fleet's CI clones openregister `development`, which has been frozen since the 9 Nov move to main, so fleet tests never ran against the new signature;
- the last release (9 Nov) still had the old signature.

**Fix chosen:** restore backward compatibility in openregister (a union-typed second parameter, the legacy named parameters kept, a guard test over the parameter names), not 860 call-site rewrites. WORKER.md now has a "PUBLISHED CONTRACTS" rule.

**How to apply:**
- Any refactor brief for openregister (or any app other apps call) must forbid signature changes on lib/Contract and on fleet-called classes.
- Keep fleet CI pointed at the openregister line that will actually be released, which is `main` since ADR-122.
- A quality score that rewards fewer parameters will happily trade away API stability.

Related: [[hub_blast-radius]] [[develop-on-main-with-stable-version-branches]] [[the-instrument-answers-about-something-adjacent]]

**Restoring it (ORBC, 14 Nov):** #10464 restores ObjectService. ARCH2's scan tool counts its breaking fleet call sites going from 2,259 to 0. Trap: putting the release's parameters first and the options object last broke about 600 unit tests, because test doubles read arguments by position and main's callers name `options:`. The fix that worked: main's value-object parameters keep main's names and positions, the release's names follow with the release's defaults, and positional release calls are recognised by type in the shared slots. For interfaces with many implementers on main, no single signature fits both, so the interface name the fleet implements must keep the release shape and main's form gets a new name.

**Decision changed (Ruben, 15 Nov 2026):** #10464 stays parked (it costs 0.02 module coupling on main). Instead the fleet apps migrate to main's option-object API (lane ORMIG, dossiq first). Until openregister releases from main, migrated apps need main, not the 9 Nov release. A coordinator instruction to land #10464 past its floor was refused by the permission classifier: overriding a quality floor is Ruben's call, not a lane's.

**Migration done (lane ORMIG, 15 Nov):** dossiq, pipelinq, portaliq, launchpad, hermiq, opencatalogi, shillinq, larpinq, humaniq, planninq, filinq migrated to main's option objects and merged into development; CI in those apps now installs openregister `main`. Tooling (AST rewriters for calls and test doubles, `LegacyObjectArgs` helper) in `~/sig-lanes/ormig/tools`, resume notes `~/sig-lanes/ormig/RESUME.md`.
- Trap: `conduction/hydra-gates` (v1.16.1) ships `contracts/ObjectServiceInterface.php` in the RELEASE shape and claims `OCA\OpenRegister\Contract\` as a runtime PSR-4 prefix; tests that load it break against main, and at runtime it can shadow openregister's own interface. Needs a hydra-gates release with main's contract.
- Trap: positional calls (`saveObject($o, [], $reg, $schema)`) and spreads (`saveObject(...$arguments)`) do not show in a named-argument scan; two shillinq jobs pass `$register` in the `extend` slot (invalid on both versions).
