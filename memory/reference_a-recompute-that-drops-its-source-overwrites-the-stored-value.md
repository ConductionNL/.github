---
name: a-recompute-that-drops-its-source-overwrites-the-stored-value
description: "A recompute that cannot see its source overwrites the stored value"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---
# A recompute that cannot see its source overwrites the stored value

**2026-08-29 · openregister#3075 · found via dossiq's last red E2E**

## The shape

OpenRegister's `x-openregister-calculations` supports a `sequence` node. By
deliberate design it reserves a running number **only on create**: the
`SequenceContext` is passed only by `CalculationOnSaveListener` on the create
path, and off that path `CalculationEvaluator::sequence()` returns `null`.

That is correct for the evaluator. It is catastrophic for the three callers
that **persist** the result, because they wrote the recomputation back
unconditionally:

```
identifier = concat(year(startDate), "-", sequence(yearly, pad 4))

create  ->  "2026-0013"          (context present)
update  ->  "2026-"              (context null; concat renders null as "")
                                  ... and the listener STORED that
```

The docblock said the null context means "a re-materialise never burns a fresh
number". True — but the *intent* was to preserve the assigned number, and the
code destroyed it. **The prose described preservation; the predicate performed
an overwrite.**

## Why it surfaced as something else entirely

dossiq's `case.identifier` is the statutory zaaknummer: `readOnly: true` AND
sequence-calculated. Once the stored value was truncated, the edit form (which
faithfully round-trips the value it was rendered with) tripped readOnly
enforcement:

```
PUT .../objects/dossiq/case/{id} -> 400
"Cannot modify readOnly property: identifier"
```

So **no case could be edited at all**, and the E2E failure presented as
"edited title did not persist" — visually identical to a *different*,
already-fixed frontend bug (nextcloud-vue #850, the CnDetailPage
mounted-before-record race). Two unrelated causes, one symptom. The library
version had already been ruled out; only the trace bytes separated them.

🔑 **The trace settled it in one read.** `gh run download <run> -n
playwright-traces`, unzip, then walk `*.network` for non-GET requests. The
response body named the property and the request body proved the client sent
back exactly what the server had handed it. Reasoning from the test name would
never have got there.

## The tell that generalises

Two GETs to the **identical URL**, 30ms apart, returned different values
(`"2026-0011"` then `"2026-"`). That is not a caching artifact — it means
something wrote in between. Confirmed it was a real stored write, not a
read-time overlay, by checking that both read paths
(`RenderObject::applyVirtualCalculations`, `ManifestService::applyCalculations`)
explicitly `continue` on `materialise: true`.

## Blast radius — the same bug sat in three places

| path | consequence |
| --- | --- |
| `CalculationOnSaveListener` (update) | every edit destroys the number |
| `TemporalCalculationSweepService` | reports a spurious change every pass, re-saving every object nightly |
| `occ openregister:rematerialise-calculations` | rewrites **every** identifier in a register — and dossiq's own schema descriptions tell admins to run it |

⚠️ **A guard written at one call site is not a guard.** The rule ("a
context-less sequence must not be materialised") had to move into
`CalculationEvaluator::expressionUsesSequence()` so all three could ask it.

## Verifying a fix like this

Reverting `lib/` and re-running the new test reproduced production exactly
(`-'2026-0013' / +'2026-'`). **A test that passes with the fix proves nothing
until you have watched it fail without it.**

Local PHPUnit for openregister outside the container: `nextcloud/ocp` declares
NO composer autoload, so OCP classes come from the real `lib/base.php`. Use
`--bootstrap tests/bootstrap-unit-standalone.php`, which registers the OCP
PSR-4 prefix itself.

⚠️ **Never symlink a `vendor/` from another checkout to test a patch** —
composer's autoload `$baseDir` resolves through the symlink to the REAL tree,
so you silently test the unpatched code. Copy it. (Verified the copy resolved
correctly by forcing a class load and reading the path in the error.)

## Cross-app note

dossiq's E2E installs `ConductionNL/openregister` at `ref: development`, so an
openregister fix reaches dossiq's next run with no dossiq change. Check
`additional-apps:` in an app's `code-quality.yml` before assuming a platform
fix needs a leaf-app bump.
