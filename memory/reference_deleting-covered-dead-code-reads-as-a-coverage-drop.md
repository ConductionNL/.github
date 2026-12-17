---
name: deleting-covered-dead-code-reads-as-a-coverage-drop
description: The coverage ratchet fails a dead-code cleanup because the deleted statements were covered; every fleet app ships a coverage-guard.php too old to know that
metadata:
  node_type: memory
  type: reference
  originSessionId: 52d46130-550c-43fa-b074-2e9b98b8d718
  modified: 2026-08-20T22:45:39.575Z
  hub: hub_quality-coverage-and-tests
  visibility: public
---

Clearing PHPStan 2 dead-code findings deletes statements. Those statements were
usually **covered** — dead code that tests still walked through. So the ratio dips
even though nothing became less tested, and `Guard coverage baseline` fails.

decidesk PR #774:

```
Changed files, base:    76.68%  (1782/2324 statements)
Changed files, head:    76.49%  (1763/2305 statements)
FAIL: coverage of the files this change touches dropped by 0.19%.
```

19 statements deleted, **all 19 covered**. Reading the percentage alone calls this a
regression; the counts are what say otherwise. This is the concrete form of
[[coverage-guard-fails-on-measurement-noise]] — *read the DENOMINATOR, not the %*.

## The fix is prescribed, and the guard says so itself

```
scripts/coverage-guard.php predates --deletion-neutral, so deleting well-tested
dead code will still read as a coverage drop. Copy the canonical version from
ConductionNL/.github at quality-config/coverage-guard.php to pick it up.
```

Canonical copy: `ConductionNL/.github@main` → `quality-config/coverage-guard.php`
(837 lines). Verify with `php scripts/coverage-guard.php --capabilities`, which must
list `deletion-neutral` alongside `against`, `update-baseline`, `changed-files`.

**Checked 2026-08-21: ALL NINE PHP apps ship the stale 434-line copy** (decidesk,
doriath, scholiq, openbuild, hermiq, pipelinq, shillinq, larpingapp, portaliq) — zero
`deletion-neutral` hits in any of them. So this resurfaces on every dead-code cleanup
until each app's copy is refreshed. The shared workflow expects the app copies to be
byte-identical to the canonical one, so refresh wholesale rather than patching.

**Do not "fix" this by disabling the ratchet or by baselining it.** The guard is doing
its job on real coverage losses; only its deletion arithmetic is out of date.

Related: [[coverage-guard-fails-on-measurement-noise]], [[parity-not-green-is-the-merge-gate]], [[gates-that-lie-about-their-own-subject]].
