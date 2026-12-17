---
name: a-guard-that-cannot-be-set-is-always-off
description: "RegisterMapper's four logging branches were guarded by isset($this->logger) on a property never injected, so all were permanently dead; plus my own two self-inflicted versions of the same shape"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3dd900b7-657d-4118-8eb5-12fc4ba1151f
  modified: 2026-08-24T08:06:41.578Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Found 2026-08-24 diagnosing openregister#2820.

## 🔴🔥 `isset($this->x)` ON A PROPERTY NOTHING INJECTS IS ALWAYS FALSE

`RegisterMapper` carried four logging call sites — `info` on every lookup,
`debug` + `warning` around the pre-filter existence probe, and an **`error` for
the miss** — each wrapped in `if (isset($this->logger))`. `MultiTenancyTrait`
adds more, and its docblock says plainly: *"The trait does not declare the
$appConfig and $logger properties... Classes should define this property
themselves if needed."*

`RegisterMapper` never did. Not a constructor parameter, not a declared
property, never assigned. **Every branch was dead code that reads as working
instrumentation**, and no tool flags it: `isset()` on an undeclared property is
legal PHP and simply returns false.

🔑 **It survived because `Application.php` registers the mapper through an
explicit `registerService` factory.** A factory OVERRIDES autowiring, so an
argument omitted there is never supplied at all — silently. Autowiring would
have caught this the moment the parameter was added. Anywhere a DI factory is
written by hand, an omitted dependency is invisible.

⚠️ **The dead line was the one that would have solved the bug.** The `error`
branch logs `existsBeforeFilter`, which separates *"no such row"* from *"the row
matched and then a filter removed it"* — a bad identifier versus a scoping bug.
#2820 is the second and presents as the first. Instead of one log line it cost a
psql session, a column-type check and a code read.

🔑 **And I published a wrong inference from that silence.** I wrote in the issue
that `RegisterMapper::find()` "is never called", reasoning that a Debug-level run
logged no `[RegisterMapper]` lines. The absence of logs from a class that CANNOT
log proves nothing. Corrected it on the issue — but a wrong diagnosis in a bug
report sends the next person down a dead end, so check *whether the instrument
can speak* before reading its silence as evidence. Fixed in openregister#2822
with tests that assert the diagnostics actually emit (mutation-checked: removing
the constructor argument again fails them).

## The same shape, twice, in my own work that day

- 🔴 **My import wrapper reported `ok` 46 times over HTTP 404s.** It parsed the
  pipeline's JSON for `planned`/`written` and defaulted BOTH to `'?'` on a parse
  failure — then compared them. `'?' == '?'`, so every failure printed `ok`.
  The exact absence-reads-as-success shape I keep filing against other people's
  tools. **Never let a failure default land on a value the success test accepts.**
- 🔴 **I edited a module while a job was importing it — twice.** `config.py` was
  half-written for a few seconds and nine projects died on `NameError`. Stop the
  job, edit, restart. Related: `kill` on `nohup timeout N cmd` kills `timeout`,
  not the child → [[a-backup-validated-against-itself]].

## Also worth keeping

⚠️ **A coverage guard failing on a real fix can still be right.** #2818's first
push added two uncovered statements (a cache lookup + an `instanceof`) inside a
deep private bulk path no unit test reaches — 0.11% down on surviving code. The
fix was NOT a test that only touches those lines: the duplicated decision WAS the
defect, so the judgement moved into the method the tests already cover, taking
the uncovered statements with it. 🔑**when the ruler complains about a fix, check
whether it is pointing at a design smell before you pad the number.**

Related: [[the-instrument-reported-success-four-times]],
[[ci-instruments-that-lie]], [[dead-gates]].
