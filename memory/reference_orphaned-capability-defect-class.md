---
name: orphaned-capability-defect-class
description: "Orphaned capability = implemented + spec says done + tests pass, but NOTHING invokes it → feature 100% dead while app looks healthy. 55 found fleet-wide. Now caught by hydra gates 56/57."
metadata:
  node_type: memory
  type: reference
  originSessionId: f584e432-3024-4494-9693-cc738874b5f4
  hub: or-gotchas
  visibility: public
---

**The defect class.** A service/guard/emitter is implemented, its spec says `done`, its unit tests pass — but **nothing ever invokes it**, or the invoker names a class/method that doesn't exist. The feature is **100% dead while the app looks healthy**. Invisible to the test suite because *every piece is correct in isolation*; only the wiring between them is broken. Same shape as [[or-entity-missing-hydrate-silent-dataloss]] (or#368) and [[or-objectservice-findall-signature-and-fake-drift]].

**Confirmed instances (shillinq, 2026-07-13):**
- `FxRevaluationService` — `SoftCloseExecutor:406` probed `container->has(...)` for a class that **never existed** → `fxPostings: 0` forever. (fixed PR #403; **2 MORE phantom probes remained** — IFRS15 wrong namespace, IFRS16 class absent → issue #416. *A "fixed" phantom probe is not proof the others are gone — grep for the whole pattern.*)
- Stock→COGS — valuation/COGS **consumers existed, no producer**: only GRN + cycle-count ever wrote a StockMove; nothing referenced SalesOrder/ARInvoice. Stock only ever grew, COGS never posted from a sale. Voided 4 "done" specs. (PR #404)
- `GRIRClearingService::createGRIRPosting()` — fully implemented, **zero callers** → accrued-not-invoiced never hit the balance sheet. (PR #414)
- **17 lifecycle guards named in `register.d` that DO NOT EXIST** (`VatSubmissionGuard`, `APGuard`, `GLReversalGuard`…) + `PeriodCloseGuard::trialBalanceVerifies` (class exists, method doesn't). 🔥 **NOT silent bypasses — HARD-BROKEN transitions**: OR's `LifecycleGuardRegistry::resolve()` **throws** and `LifecycleValidationListener:218` does **not** catch. (A research subagent mis-called these "silent control bypasses"; reading OR core disproved it. **Verify the failure mode in OR core before designing the fix — it inverts the remedy.**) 15 implemented + DI wired, PR #432/#437, issue #425.
- Mollie payment provider was a **log/stub adapter only** → pay-by-link could never collect money (real provider shipped as openconnector leaf #149/#150).

**FLEET-WIDE BLAST RADIUS** (hydra gates 56/57, first run): **55 zero-caller write capabilities** — shillinq **28**, openregister **16**, openconnector **9**, docudesk **2**. Spot-checked (no `->method(`, no `self::`/`parent::`, no callable-array) = genuine. Gate A clean everywhere (proves #432 holds).

**THE FIX — hydra gates 56/57** (PR #104/#105, `scripts/lib/check_register_handler_resolution.py` + `check_orphaned_write_capability.py`):
- **56 register-handler-resolution**: every class FQCN + method referenced from a schema register JSON must resolve (catches missing class AND class-exists-but-method-missing).
- **57 orphaned-write-capability**: every public side-effecting `lib/Service/**` method needs ≥1 non-test caller **or a recognised indirect seam**. ⚠️ Seams that are NOT orphans (or the gate is noise and gets ignored): OR-invoked `"handler"` entries in register.d, listeners in Application.php/info.xml, background jobs in info.xml, CLI commands, DI-autowired NC hooks, documented `Log*Adapter` seams.
- ⚠️ hydra `CLAUDE.md` + aggregator `hydra-gates/SKILL.md` still don't list 56/57 (that index was already ~12 gates stale) — gates function regardless.

**How to hunt it manually:** (a) grep every public write/post/dispatch/emit method for non-test callers; (b) grep for `container->has(...)` / `class_exists(...)` / "delegate absent → skip" probes; (c) both event directions — listeners for events nobody dispatches, events nobody listens to; (d) every FQCN+method in `register.d`.

**Meta-lesson:** "130 specs / 230 archived changes" ≠ 130 working features. Spec-says-done + green suite is **not** evidence a feature runs. When auditing an app that *looks* complete, hunt dead wiring before writing new features — see a private note.
