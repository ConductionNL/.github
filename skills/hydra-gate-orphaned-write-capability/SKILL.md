---
name: hydra-gate-orphaned-write-capability
description: Detect PUBLIC methods on lib/Service/** that perform a side effect (posting/creating a GL transaction or journal entry, saving an OpenRegister object, dispatching an event, emitting a notification, writing a file/export) with ZERO production callers and no recognised indirect invocation seam. Observed 2026-07-13 on shillinq (orphan-capability-sweep) — DisposalJournalEmitter::emit(), IntercompanyJournalService, the inventory-cogs-posting.json declarative posting path, five Payroll*HandoffService classes, and OssInvoiceRouter::route() were all fully implemented and unit-tested by calling the class directly, but had zero production callers — the capability was 100% dead while every existing gate and the test suite stayed green.
metadata:
  category: Hydra pipeline gate
  tags: [hydra, mechanical-gate, orphaned-capability, dead-code, owasp-a01]
---

## Purpose

`hydra-gate-orphan-auth` (gate 6) already catches READ/GUARD-shaped methods (`is*`/`requires*`/`validate*`/`authorize*`/`check*`/`ensure*`/`verify*`/`assert*`) that are implemented but never called — the classic "auth check exists but nothing invokes it" shape. This gate closes the mirror-image gap: WRITE-shaped methods on `lib/Service/**` — the ones that actually POST a GL transaction, SAVE an OpenRegister object, DISPATCH an event, EMIT a notification, or WRITE an export — that are fully implemented, pass their own unit tests (which call the method directly), and are spec'd "done", but that nothing in the running application ever actually invokes.

This is the single most common shape found in the 2026-07-13 shillinq orphan-capability sweep (13 issues filed): `DisposalJournalEmitter::emit()` (fixed-asset disposal gain/loss never reaches the ledger), `IntercompanyJournalService` (the matching half runs, the journal half never posts), the `inventory-cogs-posting.json` declarative `postCOGS`/`postReceipt`/`postVariance` path (nothing sets the triggering field, so the entire `InventoryGLConfig` posting path is dead), five `Payroll*HandoffService` classes (jaaropgave/LH-afdracht/UPA/LIV-LKV/WKR handoffs all dead), and `OssInvoiceRouter::route()` (invoices never classified into the OSS VAT regime, even though the downstream generator IS wired). Every one of these looked healthy: green tests, ticked spec checkboxes, clean PHPCS/PHPStan. Only a caller-existence sweep proves the feature is actually reachable.

**This gate's false-positive risk is high, and that risk is the whole design problem.** A large fraction of legitimate write-shaped service methods are invoked NOT via a literal `->methodName(` call site but through one of several sanctioned indirect seams the fleet uses everywhere. Flagging any of those as orphans makes the gate noise, and noisy gates get ignored (exactly what happened to the informal sweep before this gate existed — the orchestrator's `hydra-gates` wrapper is the only enforcement mechanism that runs on every PR without a human having to remember to look).

**Worse than noise: this gate's output gets ACTED ON by deleting code.** The fix action for a real finding is "wire it in or delete it", so a false positive here does not merely waste attention — it argues for removing a working feature. Observed 2026-07-14 (hydra#106): the gate reported `ObjectService::clearCurrents()` as a zero-caller orphan while openconnector's `EndpointService` called it from six live sites; the caller index was built per-repo, so the callers were simply outside the gate's field of view. Deleting on the gate's word would have broken endpoint rendering.

The rule that follows from that: **every verdict this gate prints must be PROVABLE from the code on disk. When deadness cannot be proven, the gate stays silent rather than guessing.** Silence costs a missed true positive; a wrong "dead" verdict costs a working feature. Those are not symmetric.

## Check

Implemented as a Python helper (`scripts/lib/check_orphaned_write_capability.py`), invoked over every `lib/Service/**/*.php` file (diff-scoped per ADR-020):

1. **Candidate selection**: a `public function` whose name starts with one of the WRITE verbs — `post`, `create`, `save`, `emit`, `dispatch`, `notify`, `write`, `export`, `generate`, `submit`, `record`, `settle`, `clear`, `reconcile`, `seed`, `publish`, `issue` — using a camelCase boundary check (`postJournalEntry` matches, `postal` does not).
2. **Bodiless declarations are never candidates**: an `interface` / `trait` file, or an `abstract public function foo();` inside an abstract class, declares no body — there is nothing that can be dead. Only the concrete implementation's deadness matters, and that file is scanned on its own merits.
3. **Class-level exemptions** (checked first, cheapest):
   - `Log*Adapter` class name → entire class exempt (documented intentional log-only seam — see below).
   - Class short name appears as the 2nd argument of a `registerEventListener(Event::class, Listener::class)` call anywhere under `lib/AppInfo/Application.php` → entire class exempt (invoked by the NC event dispatcher, not a named call site).
   - Class short name appears inside a `<job>FQCN</job>` entry in `appinfo/info.xml` → entire class exempt (invoked by the NC background-job scheduler).
4. **Method-level exemptions**:
   - A preceding docblock carries `@orphaned-write-capability exclude <reason>` (>= 10 chars) → that one method exempt.
   - `(ClassShortName, methodName)` appears as an OR-invoked `handler`/`guard`/`requires`/`save`/`fallbackGuard`/`preconditions` reference anywhere under `lib/Settings/**register**.json` / `register.d/*.json` (built via the SAME JSON walk as gate-51, so a real register.d entry always counts) → exempt.
5. **Caller check**: a `->methodName(` occurrence ANYWHERE in `lib/` (including the SAME file — a same-class helper call is a legitimate call site, mirrors gate-6's convention) and excluding `tests/` — if found, the method is wired; if not, it's flagged.

### Cross-app caller awareness (the hydra#106 fix)

The caller index is **not** always built from one repo:

- **Leaf apps** (shillinq, procest, pipelinq, docudesk, ...) — their services are consumed only by that app (ADR-022: apps consume OpenRegister's abstractions, not each other's), so the app's own `lib/` is the whole world and a zero-caller verdict is sound. Unchanged behaviour.
- **Foundation repos** (`openregister`, `openconnector` — the `FOUNDATION_APPS` set in the helper) — their public methods exist precisely to be called from sibling apps. A per-repo index cannot prove deadness. The gate discovers **sibling app checkouts next to the repo** (a directory qualifies only if it has BOTH `appinfo/info.xml` and `lib/`) and folds their `lib/` trees into the caller index.
- **FAIL SAFE — no siblings on disk ⇒ report nothing.** In a single-repo CI checkout, "zero callers" is indistinguishable from "the callers live in a repo we cannot see". The gate prints a `SKIP:` line to stderr explaining why and exits 0. **A missing sibling repo must never turn a live method into a false "dead" verdict.**
- The index is keyed on method **name** only, not FQCN. This is deliberately over-permissive: a name collision inflates the caller count and *suppresses* a finding. That is the fail-safe direction — the gate errs toward silence, never toward calling live code dead.
- `HYDRA_OWC_FOUNDATION=1` forces foundation treatment for a repo not in the set (useful when a new shared repo appears, or for a worktree whose basename is not the app name).

### App root comes from the FILE, never the cwd

The owning app root is derived by walking up from each scanned file to its `appinfo/info.xml` (falling back to the parent of the nearest `lib/` component **on the file's own path**). It is **never** taken from `os.getcwd()`, and one invocation may carry files from several repos — each is judged against its own seams and its own caller index.

This matters more here than anywhere: under the old cwd-derived behaviour, a fleet sweep run from `apps-extra/` passing `openregister/lib/Service/ObjectService.php` resolved `app_root` to the *sweep dir*, so the foundation check saw basename `apps-extra`, never scanned siblings, and reported `clearCurrents` dead again — re-creating the exact FP the cross-app fix exists to eliminate. The seam builders were blinded the same way (`<cwd>/lib/Settings` does not exist ⇒ every seam empty ⇒ every seam-exempt method a false positive). Gate-56 shipped this identical bug and produced 242 false positives (hydra#108/#109).

Each finding prints: `<file>:<line> method=<name> rule=orphaned-write-capability class=<ClassShortName>`.

Run directly (from the app root):
```bash
python3 scripts/lib/check_orphaned_write_capability.py $(git ls-files 'lib/Service/*.php')
```
Or as a fleet sweep, from the dir holding the checkouts — repo-qualified paths, siblings resolved automatically:
```bash
python3 hydra/scripts/lib/check_orphaned_write_capability.py openregister/lib/Service/*.php
```
Enumerate with `git ls-files`, **not** a bare `find`: a nested `custom_apps/` (a whole NC server tree inside the working dir) or a vendored copy of another app would otherwise mask the repo's own files and pollute the scan. The bash wrapper uses the shared `_enum_tracked()` helper for exactly this reason (see `openspec/specs/gate-file-enumeration/`).
Via the full gate suite:
```bash
./scripts/run-hydra-gates.sh --scope-to-diff
```

## Fix action

Two legitimate outcomes:

1. **Wire the call in.** Find the transition/flow that should trigger the capability and add the call — usually a listener, a controller action, or a register.d `handler` entry (in which case ALSO run gate-51 to confirm the handler string resolves).
2. **Delete the method.** If the capability is genuinely superseded or was scaffolded ahead of a feature that got cancelled, delete it — an implemented-but-unreachable write path is not "future-proofing", it's a landmine for the next person who assumes the tests prove it runs in production.

If the capability is real but deliberately deferred to a follow-up PR, add `@orphaned-write-capability exclude <reason>` naming a tracking issue — don't silence the gate with a vague reason.

## Scope + false positives — read this before treating any finding as real

- **`Log*Adapter` classes are a documented, intentional pattern** (~15 in the shillinq fleet: `LogCreditScoreFetchAdapter`, `LogDunningChannelAdapter`, `LogPostNLAdapter`, ...) — each is an explicit port binding pending a real integration. Never flagged.
- **Event listeners and background jobs** are invoked by the NC framework, not a named call site — the class-level exemption in step 2 handles both; if a NEW listener/job shape doesn't match (e.g. registered via a helper function instead of a literal `registerEventListener(...)` call), that's a gap to extend the helper, not a reason to hand-wave the finding.
- **Register.d handlers are the single most common false-positive vector** — `AcmReportGenerator::submit`, `RecurringInvoiceGenerator::runScheduled` and similar OR-invoked handlers have ZERO PHP call sites by design. The gate builds its seam set from the SAME JSON the register.d file ships, so this is a real check, not a guess.
- **CLI commands** (`lib/Command/*.php`) are out of the `lib/Service/**` scope this gate inspects, so they never collide with it; a Service method called only from a Command class still needs a real `->method(` call site in that Command file, which the caller search already covers (Command files live under `lib/`).
- **Getter/guard-shaped methods are never candidates** — `get*`/`is*`/`has*`/`find*`/`list*`/`validate*`/`check*`/`ensure*`/`require*`/`authorize*` don't match any WRITE verb prefix; they're gate-6's territory.
- **Diff-scoped** (ADR-020): with `--scope-to-diff`, only Service files touched by the PR are checked — legacy dead code in an untouched file never blocks an unrelated PR (though the fleet-wide sweep this gate exists to prevent recurrence of should be run full-repo periodically — see the fleet-wide counts in the gate's build report).

## Implementation notes

- Helper: `scripts/lib/check_orphaned_write_capability.py`. Tests: `scripts/lib/test_check_orphaned_write_capability.py` (8 unit tests — zero-caller flagged, direct caller not flagged, register.d handler seam, event-listener seam, background-job seam, Log*Adapter seam, exclude annotation, getter/guard names never candidates).
- Real fixture proof: `scripts/test-fixtures/orphaned-write-capability-fail/` (1 finding — a zero-caller `emit()`) and `scripts/test-fixtures/orphaned-write-capability-pass/` (0 findings — one method per seam type: direct caller, register.d handler, event listener, background job, Log*Adapter, exclude annotation). Run both via `scripts/lib/test_gate_orphaned_capability_fixtures.sh`.
- Wired into `scripts/run-hydra-gates.sh` as gate 52.

## Sample output

Sample gate output is in [examples/](examples/):
- [examples/pass.log](examples/pass.log) — what stdout looks like when this gate is green
- [examples/fail.log](examples/fail.log) — what stdout looks like when it finds an orphaned write method; per-finding detail is in `/tmp/hydra-gate-orphaned-write-capability.log`.
