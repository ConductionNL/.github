---
name: hydra-gate-register-handler-resolution
description: Verify every class/FQCN + method referenced from an OpenRegister register JSON (lib/Settings/**/*register*.json, lib/Settings/register.d/*.json) — lifecycle guards (requires/guard/save/fallbackGuard/preconditions) and calculation/aggregation/notification handler entries — resolves to a class that actually exists in the repo AND, when a ::method suffix is present, a method that exists on it. Observed 2026-07-13 on shillinq (orphan-capability-sweep, issue #425) — 17 guard classes referenced from register.d requires/guard/save/fallbackGuard entries did not exist at all, and PeriodCloseGuard::trialBalanceVerifies referenced a real class but a method that was never written. Because OpenRegister's LifecycleGuardRegistry::resolve() throws uncaught in LifecycleValidationListener, every one of those lifecycle transitions hard-fails at runtime.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, orphaned-capability, register-json, lifecycle, adr-031, owasp-a01]
---

## Purpose

OpenRegister's declarative register JSON lets an app author reference a PHP class/method by STRING — a lifecycle guard's `requires`/`guard`/`save`/`fallbackGuard`/`preconditions`, or a calculation/aggregation/notification `handler`. Nothing in PHPCS, PHPStan, Psalm, or the unit test suite checks that string against the actual class tree, because the reference lives in JSON, not PHP — static analysis tools never see it, and a unit test that calls the guard class directly (bypassing the JSON lookup) proves nothing about whether the STRING resolves.

This is the "orphaned capability" defect class at its worst: the spec is ticked, the guard class may even be beautifully implemented and unit-tested, but the register.d entry that is supposed to WIRE it in points at a class or method that does not exist. The consequence isn't silent — OpenRegister's `LifecycleGuardRegistry::resolve()` throws a `RuntimeException`, uncaught in `LifecycleValidationListener::handle()` — so the transition hard-fails with an HTTP 500 the first time any user attempts it. The feature looks "done" right up until the first real click.

**Observed 2026-07-13 (shillinq, orphan-capability-sweep, issue #425 — the single worst finding of a 13-issue sweep):** 17 guard classes named in register.d (`VatSubmissionGuard`, `BcfSubmissionGuard`, `Iv3XmlValidationGuard`, `Iv3SubmissionGuard`, `GLReversalGuard`, `WriteOffReasonGuard`, `APGuard`, `FiscalYearGuard`, `ProjectCloseGuard`, `KorLockoutGuard`, `SteekproefSampler`, +6 more) simply did not exist anywhere in `lib/`. Separately, `OCA\Shillinq\Lifecycle\PeriodCloseGuard::trialBalanceVerifies` referenced a class that DOES exist (`lib/Lifecycle/PeriodCloseGuard.php`) but a method that was never written (`grep -c "function trialBalanceVerifies"` → 0). Both shapes are covered by this gate.

## Check

Implemented as a Python helper (`scripts/lib/check_register_handler_resolution.py`) — no separate bash logic beyond file discovery, mirroring gate-28/gate-31's pattern:

1. **File discovery**: every `lib/Settings/*register*.json` and `lib/Settings/register.d/*.json` file (diff-scoped per ADR-020 when `--scope-to-diff` is set).
2. **Recursive JSON walk**: for every dict key matching `handler` / `guard` / `requires` / `save` / `fallbackGuard` / `class` / `preconditions`, inspect its value:
   - A **string** value matching the FQCN pattern (contains a namespace separator, optionally `::method`) is checked.
   - A **list** value (the `preconditions` shape) has each string item checked the same way.
   - A **dict** value (the declarative CEL `{"type":"precondition","conditions":[...]}` guard form) is NOT a class reference and is silently skipped — this is the false-positive guard that matters most, since roughly half of `guard` usages in the fleet are this declarative form, not a PHP class.
3. **Resolution**: split `FQCN::method` on `::`. Resolve the FQCN via the PSR-4 convention (`OCA\<App>\<Sub...>\<Class>` → `lib/<Sub...>/<Class>.php`); if the conventional path doesn't exist, fall back to a repo-wide search for a line-anchored `class <ShortName>` declaration (so an unconventional path doesn't false-positive a class that really does exist). If a method is named, grep the resolved file for a line-anchored `function <method>(` declaration.
4. **Suppression**: a sibling key `<key>Exclude` (e.g. `requiresExclude`) holding a reason string of >= 10 characters at the SAME object level suppresses every reference under `<key>` in that object — mirrors the fleet's `@spec exclude <reason>` / `@e2e exclude <reason>` convention, adapted to pure JSON (which has no comments).

Each unresolved reference prints one line: `<file>:<json.path> rule=guard-class-not-found|guard-method-not-found target=<FQCN>[::<method>]`.

Run directly:
```bash
python3 scripts/lib/check_register_handler_resolution.py lib/Settings/register.d/*.json
```
Via the full gate suite:
```bash
./scripts/run-hydra-gates.sh --scope-to-diff
```

## Fix action

Two legitimate outcomes, depending on which rule fired:

1. **`guard-class-not-found`** — the class was never written. Either implement it (the register.d entry is the SPEC — build the guard/handler class the transition needs), or if the reference is a genuine leftover from an abandoned approach, remove the `requires`/`guard`/`handler` entry from the register JSON (an unguarded transition is a deliberate choice, a phantom-guarded one is not).

2. **`guard-method-not-found`** — the class exists but is missing the specific method. Add the method (usually a short boolean-returning precondition check, following the pattern of the class's sibling methods), or fix the register.d string if it's referencing the wrong method name after a rename.

Never "fix" a finding by adding a bare `<key>Exclude` reason unless the capability really is intentionally deferred — the exclude marker is a paper trail, not a way to silence the gate. A believable reason names a tracking issue.

## Scope + false positives

- **Declarative CEL guard objects** (`"guard": {"type": "precondition", ...}`) are never flagged — only string/list-of-string values under the handler keys are treated as class references.
- **Non-FQCN strings** under a handler key (rare, but e.g. a bare role name) are skipped — the value must contain a namespace separator to be treated as a class reference.
- **Cross-app / unconventional-path classes** are still found via the repo-wide fallback search before being flagged — a class living outside the PSR-4-conventional path is not a false positive as long as it's declared somewhere in `lib/`.
- **Prose mentioning "class Foo"** inside a docblock or description string is never mistaken for the real declaration — the class-declaration matcher is anchored to the start of a source line.
- **Diff-scoped** (ADR-020): with `--scope-to-diff`, only register JSON files touched by the PR are checked — legacy debt in an untouched register never blocks an unrelated PR.

## Implementation notes

- Helper: `scripts/lib/check_register_handler_resolution.py`. Tests: `scripts/lib/test_check_register_handler_resolution.py` (7 unit tests — missing class, missing method, both-resolved, bare-class-no-method, exclude-suppression [long + too-short reason], declarative-object + role-string non-matches).
- Real fixture proof (not just synthetic strings): `scripts/test-fixtures/register-handler-resolution-fail/` (2 findings — a missing class + an existing class missing a method) and `scripts/test-fixtures/register-handler-resolution-pass/` (0 findings — resolvable requires/preconditions/handler entries, plus the exclude-annotation and CEL-guard-object exclusions). Run both via `scripts/lib/test_gate_orphaned_capability_fixtures.sh`.
- Wired into `scripts/run-hydra-gates.sh` as gate 51.

## Sample output

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green
- [examples/fail.log](examples/fail.log) — what stdout looks like when it finds unresolvable references; per-finding detail is in `/tmp/hydra-gate-register-handler-resolution.log`.
