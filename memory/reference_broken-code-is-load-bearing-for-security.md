---
name: broken-code-is-load-bearing-for-security
description: "2026-08-11 — three apps independently: a crash or dead predicate was the ONLY thing denying access, so repairing it converts a dead endpoint into a live IDOR"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed6daf19-d045-46b0-b960-6a16988be8ce
  modified: 2026-08-11T21:58:23.090Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

**A broken endpoint denies everyone. Repair it without landing the guard FIRST and
you have shipped the vulnerability yourself.**

Found independently by three agents in one evening, in three different mechanisms —
which is what makes it a family rather than three bugs.

| app | what was broken | why it denied everyone | the trap |
|---|---|---|---|
| **procest** | `is_array()` on `ObjectService::find()`, declared `?ObjectEntity` | predicate constant-false → `return 404` | **24 sites**; most of bezwaar/beroep + subsidie is dead |
| **pipelinq** | `find()` called **positionally**, register id landing in `?array $_extend` | `TypeError` swallowed → 404 for every caller | the predicate behind it is `$object !== null` — an **existence** check, not authorisation |
| **zaakafhandelapp** | register configured with slugs where the UI writes numeric ids | 500 / empty collections | its own first fix turned 500→200, empty→full, **with no guard behind** |

🔑🔥 **A CRASH CAN BE THE ONLY THING SUPPRESSING A WRONG PREDICATE.** pipelinq
deliberately left `Customer360Controller` (#805) unfixed for exactly this reason: the
one-line repair it had already shipped elsewhere would, there, convert a dead endpoint
into a live IDOR.

## How it corrupts the audit that is supposed to find it

⚠️ **An IDOR probe that only exercises the ATTACKER reads all three as "protected".**
The attacker gets a refusal — because *everyone* does.

- procest: **2 of 11** endpoints falsely cleared this way.
- Caught only by probing the **legitimate owner** too, whose refusal came back **in
  the wrong dialect** — a generic 404 instead of the app's own error shape.

✅ **Probe the owner alongside the attacker, and read the refusal's SHAPE, not just
its status code.** Measure each layer's dialect once, deliberately — NC group
middleware **412**, OR tenancy 404-shaped, an app guard **403** — then the *absence*
of a dialect becomes evidence.

## The review question that catches it on your own diff

🔑✅ **"Does my change make anything return 200 that previously returned an error?"**
If yes, you repaired an endpoint rather than guarded one. zaakafhandelapp caught its
own instance this way — the repair was sitting in its PR body as evidence the fix was
*good*. Corrected to **fail closed** (bad config refused: owner 400, attacker 400).

⚠️ **Order is the whole fix: land the authorisation guard, THEN repair the type error
or config.** Never the reverse, and never in one commit where the repair can outrun
review.

## Scoping it in a new app — one grep, not a call-site audit

⚠️ **Classify by WHAT THE FALSE BRANCH DOES, not by whether the predicate is
constant.** zaakafhandelapp has the identical always-true `is_array()`
(`TakenController:219`) and it is **harmless** — it selects the correct branch and
leaves a `->jsonSerialize()` dead. Constant predicate in front of `return 404` =
dead endpoint; in front of a format conversion = nothing. Counting constant
predicates alone files findings that do not exist.

🔑 **Ask the structural question first.** An app is immune if a **normalisation layer**
means entities never reach controllers: zaakafhandelapp's `ObjectQueryService::getObject()`
ends `return self::serializeObject($object)`, so it is effectively `array|null` and all
11 call sites correctly guard `=== null`. procest calls OR's `find()` directly and is
exposed. ⚠️ **The declared type lied** (`mixed`) — read the `return`, not the signature.

## Related

- 🔴 **A signature-drift FAMILY spans two call styles** (pipelinq#806, openregister#773):
  the same removed parameter yields a `TypeError` **positionally** and an
  `Unknown named parameter` when **named** — so a grep for either finds about a third
  of the family and **reads clean**. Sweep both spellings.
- Three layers reported success over pipelinq's never-executed guard: a **variadic
  double** that absorbed the fatal call, a test disabled by a **conditional self-skip
  whose condition was the defect**, and **two docblocks asserting the guard**.
  See [[a-gate-that-cries-wolf-gets-its-silences-believed]] (four more
  docblocks asserting guards that do not exist) and
  [[phpmd-baseline-autodiscovered-self-comparing-test]].
- ⚠️ Rig hazard that produced three contradictory before/after tables:
  `opcache.revalidate_freq=60` is set in `nextcloud:34.0.0-apache` **fleet-wide**, and
  `apachectl -k graceful` does NOT clear it (`php -r 'opcache_reset()'` on the CLI hits
  a *different* opcache). ✅ Cheapest fix: **make the change emit a literal the old code
  cannot contain** — stale bytecode cannot emit a string it does not have, so the
  response body proves which code ran. ⚠️ **A fix that changes only a STATUS CODE gives
  you no such evidence.** Also run one arm **twice**, or the "two runs disagree" tell is
  unavailable to you.

## 🔴🔥🔥 THE MIRROR IMAGE (2026-08-13) — **the insecure path is load-bearing for the TEST SUITE**

opencatalogi. A narrowing fix turned **all six PHPUnit cells red — 23 failures + 1 error, none
in the tests the author wrote.**

**Twenty pre-existing tests** of `show`/`attachments`/`download`/`uses`/`used` supply a catalog
through a mocked `searchObjects()` and **never configure `catalog_register`/`catalog_schema`** —
so they only ever resolved a scope **by way of the unscoped sweep**. One says so in its own
comment:

> `// Provide a minimal catalog so getCatalogFilters() resolves a non-empty scope`

🔑🔥 **The fixture is the defect, written down as a precondition. Twenty green tests were
evidence that the unscoped sweep works.**

### ✅ THE REVIEW QUESTION INVERTS FOR A NARROWING CHANGE

*"Does my change make anything return 200 that previously errored?"* catches a **repair**
shipping an IDOR.
🔑 **For a NARROWING change, ask instead: "what currently returns 200 ONLY BECAUSE NOTHING
REFUSES?"** — and **ask it of the FIXTURES, before CI.** A grep for the two config keys would
have answered it in seconds.

### ✅ THE WRONG MOVE, NAMED SO IT COULD NOT BE MADE QUIETLY

*"Leave `resolveCatalogScope()` in place with the refusal deleted — gate-50 reads **0**, the
read and an `=== ''` compare both inside the window, while nothing is enforced and the sweep
still runs."* **A gate made green by weakening it, and it would pass review.**
✅ The agent split the PR and reported **16 → 4, not 16 → 0**. 🔑 *"A red cell I understand
beats a green one I guessed at."* — and it declined to land a fixture rewrite it could not run:
**shipping a guess into the suite that exists to catch guesses.**

## 🔴 MORE INSTANCES FROM THE SAME DAY

- **procest `POST /api/stuf/{zaken,personen}` has NO AUTHENTICATION OF ANY KIND** — reaching
  case create/update, case query, **person query by BSN**, document create/update. ✅ **Nothing
  leaks because all four handlers are STUBS** (*"In a full implementation, query
  OpenRegister…"*). 🔑 **An unwritten feature suppresses a missing check, and the window closes
  silently the day someone writes the body.**
- ⚠️ **gate-7 is blind to a selector read from `php://input`** (`.github#413`) — positive-
  controlled three arms, one file, only the selector's *source* varying: shipped **0** · plant
  with `string $id` **1** · identical body reading the body **0**. **A gate keyed on method
  parameters cannot see a SOAP/StUF endpoint.**
- ⚠️ **decidesk's 7 real IDORs are deliberately unfixed**: only **1 of 10** live participant
  rows has `nextcloud_user_id`, so the obvious remedy would **403 legitimate participants** —
  and `MinutesAccessGuard` already fails closed on that predicate, **denying them today**.
  🔑 **A guard is only as good as the identity field it reads.**
