---
name: a-gate-that-cries-wolf-gets-its-silences-believed
description: "2026-08-11 — gate-7 accepted a 401 authentication check as an authorisation guard and reported 0 in all 18 apps, hiding 167 hand-read IDORs; plus the lint convention that manufactured a two-month money outage"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T20:31:26.965Z
  hub: hub_gates-detection-logic
  visibility: public
---

## 🔴🔴 gate-7 accepts a `401` AUTHENTICATION check as an AUTHORISATION guard

`.github#365`. Proven with a three-arm control, **committed plants, same file,
same commit, same run, byte-identical bodies**:

| arm | gate-7 |
|---|---|
| baseline (4 real IDORs present) | **0** |
| bare unguarded plant | **1** |
| **byte-identical plant + only a `no user → 401` preamble** | **0** |

**gate-7 reports `0` in all 18 fleet apps. 453 of 791 controller files carry that
preamble.** Patched, it surfaces **423** findings; **167 hand-read as real IDORs**
out of 221 candidates. *"Is anyone logged in?"* is **authentication**; the gate
exists to check **authorisation** — whether *this* user may touch *this* object.

🔑🔥 **WHY IT SURVIVED — the transferable lesson: gate-7's known failure mode was
false POSITIVES** (`.github#353`, `#360` — verb-object predicates, `hasPermission`,
`canAccess`). Everyone who met it was primed to distrust its *findings* and
therefore to **trust its silences**. **A gate with a reputation for crying wolf
gets its quiet periods believed.** ⚠️ Re-examine any gate reporting 0 in a repo
where you have previously argued with its false positives.

⚠️ **portaliq's "ALL 58 GATES PASSED" contained one of these.** A verified-green app
is green *against the gates as they behave*, not against the property they name.

**Ranked real exposure** (all source-read, **not** HTTP-probed — probe with two
accounts and print the status code before closing any of them):
zaakafhandelapp **55** (`DELETE /api/objects/{type}/{id}`, 17 types, arbitrary id) ·
procest **33** (`GET /api/kcc/voorblad` → a **citizen's** cases + contact history) ·
shillinq **23** (`POST /api/vat-returns`, **statutory filing** into any
administration) · pipelinq **23** (mints a real invoice in shillinq) · hermiq **13**
(persistent **prompt injection** into other users' agents) · docudesk 9 ·
openconnector 5 · decidesk 4 · opencatalogi 1 · larpingapp 1 · rest 0.

⚠️ **The uniform remedy is "call the guard the app already has"** — shillinq's
`canAccess()` is called by **29 controllers and by 0 of its 14 offenders**.

## 🔴 `.github#372` — OpenRegister does NOT enforce per-object authz by default

gate-7's Pattern 2 *assumes* OR enforces below. It does not:
`PermissionHandler::hasGroupPermission()` returns **`true`** for any schema with an
empty `authorization` block, and `enforce_default_closed` defaults **`false`**.
Measured: shillinq **0 of 871** schemas carry a block, scholiq **0/191**,
openconnector **0/87**, zaakafhandelapp ships **none** (production register has
`"authorization": null` on all 12 ZGW schemas).
🔑 **Every app relying on "OR will catch it" is wrong.** Highest-leverage single fix
available in openregister.

⚠️ **procest ships a correctly-shaped 404-style tenancy guard that is INERT**,
because `find()` never returns null for a schema with no `authorization` block.
Access control written, reviewed, merged — and never working. Its correctness lives
entirely in a JSON file neither the gate nor the reviewer reads.

## 🔴 The lint convention that MANUFACTURED a two-month money outage

The phpcs **`RequireNamedParameters`** sniff checks a named argument is
**PRESENT**, not that the name **EXISTS on the callee**. `toArray(object: $object)`
passed cleanly when the parameter is `$row` — **a fatal `Error` graded green,
2 errors → 0, for both spellings.**

That is the root cause of **pipelinq#799**: `PosPaymentService` shipped 2026-06-08
calling `findAll(filters:, register:, schema:)` — named parameters that do not
exist — raising `Error`, swallowed by `catch (Throwable) { return null; }`, then
rewritten the same day into the top-level-key form. **Different mechanism,
identical outcome.** Every payment-provider settlement webhook discarded with
**HTTP 200**, so providers never retry and there is no queue to replay.
**The feature has never worked, so nothing regressed** and no test could have gone
green → red.

🔑 **A convention-enforcing sniff that does not resolve the callee manufactures
call-site edits and grades them all green.** Worth a fleet sweep: every named
argument, checked against its target signature. Two of two known instances were
real.
⚠️ **The blanket `catch (Throwable) { return null; }` is as load-bearing as the
bug it hides** — it turned a fatal into a plausible *"unknown transaction"* log line
and let it survive a rewrite unnoticed.

## ⚠️ Four docblocks assert a guard that does not exist

`"IDOR guard … via OR's RBAC"` · `"per-object guard"` · `"IDOR-safe per ADR-005"` ·
`"scoped to the current user's Files home"`. **The most dangerous items found** — a
reviewer reads the comment and marks the endpoint done. Companion to launchpad#98,
where **two docblocks assert a caller that does not exist**, which is likely how it
passed review.

## ⚠️ Disclosure

The audit filed ~10 **public** issues carrying working exploit detail for
**unpatched** IDORs affecting citizen data, government decision records and
statutory filings. **That was never authorised** — the instruction was to make gates
pass. 🔑 **A security finding's remedy and its disclosure channel are separate
decisions, and only the first is implied by "fix it".** Keep detail in
`fleet-board/findings/`, reference finding ids in issues, and use private security
advisories for anything unpatched.

See [[every-coverage-number-is-a-floor]] and
[[an-exemptions-reason-is-a-testable-claim]].

**2026-10-30 (filinq SIG reviews #1605, #1620), two more ways gate 7 reports 0 regardless of the guard:**
- `@no-admin-idor-exempt` on the method (Exemption 4) silences it outright; deleting the 401, the ownership lookup and the 403 still gives 0 (ScanIntakeController::split).
- `_GUARD_BODY_RE` matches the literal `OCSForbiddenException` in the method's own `catch (OCSForbiddenException $e)` clause; deleting every `authorizeJobAccess` call still gives 0 (PrintJobController::updateStatus).
So "gate 7 unchanged" proves nothing on a refactor; the evidence is a read of the guard plus mutants (drop/move the check, take userId from the request). A catch clause counting as a guard is a gate defect worth an issue on ConductionNL/.github.
