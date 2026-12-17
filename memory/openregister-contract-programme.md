---
name: openregister-contract-programme
description: "OpenRegister contract programme (08-15) — ✅ ADR-084 published, gated, adopted by 7 apps"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
# OpenRegister contract programme (08-15) — ✅ ADR-084 published, gated, adopted by 7 apps

> Split out of MEMORY.md 2026-08-15 to keep the index in budget.

- 🔴🔥🔥🔥 **A NAMED ARGUMENT TO A MAGIC SETTER SETS NOTHING** → [named-args-to-magic-setters](reference_named-args-to-magic-setters-are-no-ops.md) — `setLocked(locked: [...])` over `Entity::__call` reads `$args[0]` of an ASSOC array. **Object locking returned true, wrote no lock, and dispatched ObjectLockedEvent.** 🔑 a magic method has no signature, so nothing checks how it is CALLED.
- 🔑🔥🔥 **Scope a published interface per CLASS, not per CALL** — 8 methods looked right by call count and covered **587 of 1001** consumer classes; the 414 stranded were invisible in the ranking. Per class: 25 methods → 819/829. ⚠️ two apps ship their OWN `ObjectService`, so resolve the RECEIVER before counting.
- 🔴🔥🔥 **`::class` does NOT require the class to exist** — swapping an import silently resolves `$container->get(ObjectService::class)` to the app's OWN namespace, and `instanceof` becomes permanently false. **Keep the concrete import where the concrete NAME is still used.**
- 🔴🔥🔥 **My transformer failed SILENTLY 4×**: regex string-masking broken by `// King's Day.` (240 lines mis-masked), PHP **BYTE** offsets vs Python **CHAR** indices (94 apart), unmatched short-form return types, and a `TypeError` after byte-conversion that reported "changed 0". 🔑 **a skipped file is indistinguishable from a clean one — count, and assert an invariant.**
- 🔴🔥🔥 **A gate that has only ever SKIPPED has not been shown to work** — gate-67 looked for its subject in `vendor/`, but the Hydra Gates job never runs `composer install`. It reported NOT APPLICABLE on every run *including* the lock bump meant to enable it. 🔑 **check the gate's VERDICT in a real run.**
- 📋 [uncovered-lines from the CI artifact](reference_read-uncovered-lines-from-the-ci-artifact.md) — finds the untested branch AND disproves the coverage ratchet (base leg measured 54 tests short of the same commit on development; .github#464).
- ⚠️ hydra-gates has **TWO distribution paths**: scripts float on `.github@main` (live on merge), `contracts/` needs a **TAG + lock bump**. Documented in `docs/WayOfWork/ci-cd.md` (.github#466).
- 🔴🔥🔥 **A gate that has only ever SKIPPED has not been shown to work** — gate-67 looked in `vendor/`, never installed by the gates job. 🔑 **check the gate's VERDICT in a real run.** 🔴 a skipped file is indistinguishable from a clean one — count, and assert an invariant.
- 🔴🔥🔥 **PUBLISHING INTERFACES REDDENED REPOS WITH NO COMMIT IN THEM** → [stub-mirrors-real-class](reference_stub-must-mirror-the-real-class-method-surface.md): PHPUnit splits on `addMethods`/`onlyMethods`; a drift is green locally, red only in CI. 🔑 **`gh run rerun <last-green-id>` unchanged exonerates your PR.** ⚠️ **some red assertions are TRIPWIRES — read the comment before flipping.**
- 🔴🔥🔥🔥 **A NAMED ARGUMENT TO A MAGIC SETTER SETS NOTHING** → [named-args-to-magic-setters](reference_named-args-to-magic-setters-are-no-ops.md): locking returned true, wrote no lock, dispatched the event. 🔑 a magic method has no signature, so nothing checks how it is CALLED.
- 🔴🔥🔥 **`json.load()` SILENTLY KEEPS THE LAST DUPLICATE KEY** → [json-dupe-keys](reference_json-load-hides-duplicate-keys.md): a bulk key-swap duplicated `authorization` on the one schema that already had it; my count/shape checks all PASSED while the file was malformed and 2 CI jobs failed. 🔑 `object_pairs_hook`, or the app's own `validate-json-strict.js`.

## Index detail moved out of MEMORY.md (2026-08-17)

- 🔴**AN UNCONFIGURED CASCADE IS *OPEN*** → [empty-auth-block](reference_or-empty-authorization-block-is-open-omission-closes.md): **2254/2642 live schemas + all 406 registers NULL ⇒ ~99.3% of ~1.02M rows ungoverned**, proven at the request layer. ⚠️ **`enforce_default_closed` covers writes only** · **shipping a block ≠ a live row** · **`absent` outnumbers `null` ~23:1** (a `{}` sweep reads clean).
- 🔴**A `read`-ONLY BLOCK IS THE GUARD** → [omission-is-the-mechanism](reference_declaring-read-only-authorization-denies-writes.md) — but an EMPTY/absent block is OPEN. I opened **5 PRs** re-granting writes. **measure widely, change narrowly.**
- **"phpstan: 0 errors over 207 files" IS NOT EVIDENCE OF ADOPTION** — 30 **string-keyed** container lookups phpstan cannot see.
- 🔴**ANONYMOUS OBJECT-NAME DISCLOSURE** → [anon-name-lookup](reference_anonymous-name-lookup-bypasses-rbac.md). **an endpoint more public than its neighbours is the tell** · **hunt the OPT-OUT.** ⚠️ gate-7 **always exits 0**.
- 🔴**a gate that has only ever SKIPPED is unproven** → [stub-mirrors-real-class](reference_stub-must-mirror-the-real-class-method-surface.md) (⚠️ some red assertions are TRIPWIRES) · **a tool with TWO NAMES, UI shows the broken one** → [two-names](reference_a-tool-has-two-names-and-the-ui-shows-the-wrong-one.md)
- 🔴**`#[PublicPage]` MEANS "no NC SESSION"** → [publicpage-not-anonymous](reference_publicpage-does-not-mean-anonymous.md). ✅ **ADR-085**. **ZGW/StUF/DSO are NATIONAL.**
