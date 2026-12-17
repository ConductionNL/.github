---
name: nc33-expanded-iresult-mock-pins-suite
description: "NC33 EXPANDED OCP\\DB\\IResult from 6 methods to 13. A test mock implementing it is valid on NC32 and a FATAL on NC33 — so an incomplete mock silently CAPS the whole suite at NC<=32, and nothing says so because the matrix never asks for 33."
metadata:
  node_type: memory
  type: reference
  originSessionId: af98c554-fde1-4406-bcc3-a71bb68d5142
  modified: 2026-08-07T08:45:15.826Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

2026-08-07, openconnector. Adding `stable33` to `nextcloud-test-refs` produced:

    PHP Fatal error: Declaration of OCP\DB\IResult@anonymous::fetchAssociative()
    must be compatible with OCP\DB\IResult::fetchAssociative(): array|false

🔑 **NC33 EXPANDED `OCP\DB\IResult`.**

    NC32 (6):  closeCursor, fetch, fetchAll, fetchColumn, fetchOne, rowCount
    NC33 adds: fetchAssociative, fetchNumeric, fetchAllAssociative,
               fetchAllNumeric, fetchFirstColumn, iterateNumeric,
               iterateAssociative
    and gives fetchAssociative a NATIVE `: array|false` return type.

An anonymous class that `implements \OCP\DB\IResult` but omits those members is
**valid on NC32 and a FATAL on NC33**. So an incomplete mock **silently caps the
entire suite at NC ≤ 32** — the app can never be tested against 33 while it
exists, and **nothing reports it, because the matrix never asks for 33**.

Same family as every other finding in this programme: the check was not
failing, it was **not running**.

⚠️ **The app also declared a range it could not honour.** openconnector's
`info.xml` said `min-version="28"` while the same `<dependencies>` block
declares `<app>openregister</app>`, and openregister declares
`min-version="32"`. On NC28-31 openregister refuses to install ("cannot be
installed because it is not compatible with this version of the server"), so
the app cannot function — but the **app store** advertised 28. ✅ .github
openconnector#1173 fixed both, plus `nextcloud-test-refs: ["stable32","stable33"]`.

⚠️ **The harness hid the cause**: a missing HARD dependency was only a
`##[warning]` ("Failed to enable openregister, continuing..."), so the run
continued and failed ~70s later on **missing tables** — which reads like a
migration fault and sends the investigation to the wrong layer.

**Fleet check done:** openregister's own mock
(`tests/Unit/Controller/SettingsControllerTest.php`) already declares all 13 —
unaffected. It nonetheless tests only `["stable32"]` while declaring
`max-version="34"`.

**How to apply:** before trusting a matrix, ask **which versions it actually
runs**, then whether any test double `implements` a core interface — if so,
diff that interface across the versions you claim to support. Read the
interface from `nextcloud/server` at the tag; do not infer it. And check that
an app's declared `min-version` is ≥ the max of its declared `<app>`
dependencies' floors.

Related: [[nc-autoloader-hijacks-app-namespace-in-container-tests]],
[[dead-gates]].

---

## 2026-08-10 — the same family, from ANOTHER APP's classes (hermiq / Talk)

Five `DeliveryServiceTest` cases **ERRORED rather than ran** — asserting
nothing — because the test was pinned to the INSTALLED spreed app's signatures,
which hermiq's autoloader resolves `OCA\Talk\*` to:

- `new Room()` → Talk's constructor now takes **33 required arguments**
- `use OCA\Talk\Model\Participant` → **that class no longer exists**; the real
  return type of `ParticipantService::getParticipant()` is `OCA\Talk\Participant`

🔑🔥 **`DeliveryService` itself was immune** — it resolves Talk by class-name
STRING and types every result `object`, precisely so another app's signatures
cannot reach in. **Only the TEST had the hard dependency.** When a test breaks
against a neighbouring app but the code under test does not, suspect the test's
imports before the app.

🔑 Fix is `createMock(X::class)` — a double never calls the real constructor and
follows the DECLARED type. `new ForeignClass()` in a test compiles against
whatever that app shipped the day it was written.

⚠️ These were **errors, not failures** — visible, but still 35 assertions that
had stopped happening (1493 tests: 4628 → 4663 assertions after the fix).
