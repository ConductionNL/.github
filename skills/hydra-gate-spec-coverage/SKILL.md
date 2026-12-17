---
name: hydra-gate-spec-coverage
description: Enforce @spec traceability on every changed backend (public/protected) + frontend method. A changed method must carry `@spec openspec/...` OR a reason-bearing `@spec exclude {reason}`. Diff-scoped per ADR-020 so legacy debt never blocks a PR. Invoked by the builder before push, the reviewer's mandatory block, and the fixer during a retry. Gate-16 in run-hydra-gates.sh.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, spec-traceability, adr-003, adr-020]
---

## Purpose

Per ADR-003 §Spec traceability, every meaningful method must link to the change/spec that introduced it via an `@spec openspec/...` PHPDoc/JSDoc tag. This gate enforces that **going forward, mechanically**: any method ADDED or MODIFIED in a PR must carry `@spec openspec/...` OR an intentional, reason-bearing `@spec exclude <reason>`. Untouched legacy methods are never flagged (ADR-020 — gates scope to the PR diff), so the gate enforces coverage on new work without failing every PR on the pre-existing backlog.

This gate is the **mechanical half** of the retrofit cost model: `check_spec_coverage.py --mode report` finds *which* methods lack coverage (≈0 tokens); AI is reserved only for the judgment of *which REQ* a gap maps to (annotate) or *what new spec* it needs (reverse-spec). The gate then keeps the codebase from regressing.

## What is in scope

**Backend** — public + protected methods in `lib/Controller/`, `lib/Service/`, `lib/BackgroundJob/`, `lib/Command/`, `lib/Cron/`, `lib/Listener/`, `lib/Repair/`.

**Frontend** — Vue SFC `methods:`/`computed:`/`setup()` functions, composables, Pinia/Vuex actions, and exported functions in `src/services/`, `src/utils/`, `src/lib/`, `src/entities/`, `src/store*/`.

## Exemptions (never required to carry @spec — "plumbing")

- **Backend**: `__construct`, magic methods (`__call`/`__get`/`__set`/…), simple `get*`/`set*`/`is*`/`has*` accessors with ≤2-line bodies, and everything under `lib/Db/` + `lib/Migration/`.
- **Frontend**: trivial state-passthrough getters, lifecycle hooks (`mounted`/`created`/…) with ≤2-line bodies, Vue `data()`/`render()`, `src/main.js`, `src/bootstrap.js`, and `*.spec.*`/`*.test.*`/`__tests__/`.

## The two compliant markers

```php
/** @spec openspec/changes/{change}/tasks.md#task-N */   // covered — linked to a change/spec
/** @spec exclude debug-only endpoint, never shipped */  // intentionally out of spec scope
```

```js
/** @spec openspec/changes/{change}/tasks.md#task-N */
/** @spec exclude vendor shim — upstream owns the contract */
```

- **`@spec exclude <reason>` requires a reason.** A bare `@spec exclude` (no text) is NOT compliant — it would let a method silently hide a gap, so the gate flags it exactly like a missing tag. The reason makes deliberate exclusions auditable by reviewers.
- `@spec exclude` is the per-method, in-code complement to `.opsx-ignore` (file-glob, out-of-band). Prefer `@spec exclude` when the exclusion is about one method's intent.

## Check

Run via the shared script (it diff-scopes + filters automatically):

```bash
./scripts/run-hydra-gates.sh --scope-to-diff [--base origin/development] [app-dir]
# gate-16 line: [gate-16] spec-coverage: PASS | FAIL — N method(s) missing @spec
```

Direct invocation of the helper:

```bash
# Gate mode (diff-scoped, exit code = number of uncovered changed methods):
HYDRA_GATE_BASE_REF=origin/development python3 scripts/lib/check_spec_coverage.py [app-dir]

# Report mode (full-repo, NOT diff-scoped — lists every uncovered method as JSON):
python3 scripts/lib/check_spec_coverage.py [app-dir] --mode report
```

`--mode report` emits `{"mode":"report","uncovered_count":N,"uncovered":[{"ref":"lib/...::method — missing @spec","layer":"backend|frontend"}]}` — feed this directly to `/opsx-annotate` / `/opsx-reverse-spec` so AI only touches the gaps.

## Fix action

For each flagged `path::method`:

1. **Covered?** Add `@spec openspec/changes/{change}/tasks.md#task-N` pointing at the task that introduced/owns this method (PHPDoc for `.php`, JSDoc `/** */` immediately above the declaration for `.vue`/`.js`/`.ts`).
2. **No change/spec yet?** This method is un-specced behavior — run `/opsx-reverse-spec` for its cluster (or `/opsx-annotate` if a matching REQ already exists), which creates the change + the tag together.
3. **Genuinely out of spec scope?** Add `@spec exclude <reason>` with a concrete reason (debug-only, vendor shim, deprecated-pending-removal, experiment-behind-flag). Never a bare `@spec exclude`.

This is a **bounded, mechanical fix** — always in-scope for the builder and reviewer. Don't emit a verdict with `gate-16 spec-coverage: FAIL` still present.

## Known pitfalls

- The gate is **diff-scoped**: if your change touches a file but not a given method, that method is not flagged even when uncovered. Use `--mode report` to see the full-repo backlog deliberately.
- `@spec exclude` and heuristic `plumbing` are different: plumbing is the scanner's guess (auto-exempt by the rules above); `@spec exclude` is a human's explicit, reasoned decision recorded in code.
- JSDoc must be a `/** ... */` block immediately above the declaration (blank lines / decorators between are tolerated; line comments `//` are not a docblock).

## ADR references

- **ADR-003** — `@spec` spec-traceability convention.
- **ADR-020** — gates scope to the PR diff, not the whole repo.
- Companion: `opsx-coverage-scan` (which now consumes `--mode report` for enumeration) + `opsx-annotate` / `opsx-reverse-spec` (which act on the uncovered list).

## Sample output

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green on the diff
- [examples/fail.log](examples/fail.log) — what stdout looks like when this gate finds a violation; per-finding detail is in `/tmp/hydra-gate-spec-coverage.log` so the builder/reviewer can read line-by-line and apply Fix actions deterministically. Confirm the gate is green by running `./scripts/run-hydra-gates.sh --scope-to-diff` from the app dir before pushing.
