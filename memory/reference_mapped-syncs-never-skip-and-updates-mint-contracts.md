---
name: mapped-syncs-never-skip-and-updates-mint-contracts
description: "Two openconnector legacy-engine defects, both FIXED 2026-08-20: a mapped sync could never skip (DateTime compared to an ATOM string), and every rerun minted a fresh contract identity upstream of every writer. D2 took FOUR attempts — the first three fixed the wrong layer."
metadata:
  node_type: memory
  type: reference
  originSessionId: 400eff6d-53e0-4564-a884-e6c802dfeba6
  modified: 2026-08-20T03:05:50.846Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

Found 2026-08-20 while measuring the task-2.2 baseline (openconnector). Both were
pre-existing. **Both are now FIXED and verified live** (#1306/#1307/#1309/#1311):
contract delta 0 across five consecutive runs, and the corpus went from "2000
updated, 0 skipped" to **2000/2000 skipped, nothing written**.

## D1 — a mapped synchronization can NEVER skip

Same CKAN source, 2000 datasets, steady state:

| | wall | found / skipped / updated |
|---|---|---|
| unmapped | 6.8 s | 2000 / **1854** / 146 |
| + 1:1 mapping | 17.7 s | 2000 / **0** / 2000 |

**Adding a mapping alone costs 2.6x.** The skip in `SynchronizationService`
requires, among other conditions:

```php
$sourceTargetMapping->getUpdated() < ($synchronizationContract['sourceLastChecked'] ?? null)
```

`getUpdated()` is a **DateTime**; `sourceLastChecked` is an **ATOM string**. The
data satisfied the intent — mapping `updated` 02:29:03, contract
`sourceLastChecked` 02:29:31, 28 s later — and the branch still never ran.

## D2 — an update mints a NEW contract instead of updating one

Four **distinct** contract uuids for ONE `(synchronizationId, originId)`, one per
run, every one carrying an **identical** `originHash` — so the source provably did
not change. Distinct ids, **not** versions (checked `id`, not the unprojected
`@self.uuid`).

Arithmetic confirms it on the unmapped fixture, which only updates 146/run:
`2000 + 1854 + 4x146 = 4438` = the observed contract count.

`synchronization_contract` therefore grows without bound. **528,656 rows** on the
shared dev box.

D1 and D2 **compound**: D1 pushes every object of a mapped sync down the update
path, D2 mints a fresh contract for each.

🔑 **The tell was `total` disagreeing with object count** (8000 contracts for a
2000-object sync). Before claiming duplication, rule out versioning by counting
**distinct ids for one narrow (sync, origin) pair** — and note an OR list filter
on a real property does apply, so 528,656 → 8000 was the filter working, not
failing ([[a-filter-on-a-non-property-matches-nothing]]).

Write-up: `openconnector/openspec/changes/flow-native-synchronization/benchmark-2-2.md`.
See [[or-flow-parity-programme]].

## D2 TOOK FOUR ATTEMPTS — the first THREE fixed the wrong layer

🔴🔥🔥 **THE ROOT WAS UPSTREAM OF EVERY WRITER.** Both sites in
`synchronizeContract()` read `if (($contract['uuid'] ?? null) === null) { mint; }`.
A contract loaded back from OpenRegister carries `id`, **never `uuid`** — so this
minted a FRESH identity on every rerun, and every downstream writer then
faithfully upserted on that brand-new uuid and created a row. **The writers were
doing exactly what they were told.** Fixed by `assignContractIdentity()` (#1311).

🔑🔥 **A FIX THAT LANDS AND MOVES NOTHING IS EVIDENCE ABOUT THE *LAYER*, NOT THE
SITE.** Three fixes each provably landed — verified by `docker exec grep` on the
CONTAINER, not the checkout — and the count still went 8237 → 8334 → 8431 → 8528,
exactly +1 per updated object every time. I read that invariance as "there is one
more writer to find" and hunted a fourth. It meant the cause sat above all of
them. **When a verified fix changes the number by zero, stop looking sideways and
look up.**

The three writer paths below were all real and all needed fixing — they make the
root fix *sufficient* rather than merely necessary, since none can reintroduce
the mint alone. But none of them could work while the identity was destroyed
first:

1. `SynchronizationContractService::persist()` — the delegate. Fixed first.
2. `SynchronizationService::persistContract()` — the local fallback copy.
3. **`persistBulk()`** — used when the target write is BUFFERED.
   `synchronizeContract()` pushes onto `contractWriteBuffer` and the flush calls
   `persistBulk()`; `persistContract()` is never called for those rows.

All three had the same shape: `empty($object['uuid'])` is true for **every**
contract loaded back from OpenRegister (they carry `id`, never `uuid`), so each
minted a fresh uuid over a perfectly good identity.

🔴🔥 **I SAW `persistBulk` HAD THE DEFECT AND LEFT IT.** The reasoning: the flow
node `ContractCommitNode` refuses to commit an update without a contract uuid,
so the path looked guarded. That guard is real — **it protects the FLOW engine.**
The LEGACY buffered path calls `persistBulk` directly. 🔑 **"Guarded by a caller
I checked" is not "guarded by every caller" — grep the callers, don't reason
about them.**

✅ **THE VERIFICATION THAT DECIDES IT — a flat total is NECESSARY BUT NOT
SUFFICIENT.** It reads identically whether the row was updated in place or
nothing was written at all. Use the narrowest identifier: probe origin
`86bee4b2` had accumulated **9 contracts, one per run**; after the fix the count
stayed 9 AND the OLDEST row moved `02:29:34` → `11:59:34` with `targetHash`
intact. Both halves, or you have not shown it.

⚠️ **TIMINGS TAKEN DURING VERIFICATION WERE WORTHLESS** — loadavg **15.98**,
nextcloud **88.7% CPU** (another session), against **0.36** for the original
baseline. Correctness results are COUNTS and survive a loaded box; wall clocks do
not. Check `/proc/loadavg` + `docker stats` before believing any timing.

🔑 **IDENTIFY A WRITER BY THE SHAPE OF THE ROW IT WROTE.** The duplicate rows had
**no `uuid` property and no `version`**. That ruled out `createFromArray()`
(always stamps `version: 0.0.1`) and an `ensureUuid` mint (always stores a
`uuid`), leaving only the bulk path. Faster than reading every call site.

⚠️ **`gh pr merge` MERGED A STALE PR HEAD.** #1307's recorded `head.sha` lagged
the branch tip, so the merge took the older commit and silently dropped the
follow-up. **After merging, assert the commit you wanted is an ancestor:**
`git merge-base --is-ancestor <sha> origin/development`.

⚠️ Timestamps: the container runs **UTC**, the box local is **UTC+2**. A filter
written in local time silently matches nothing (I scanned for `>= 10:` while the
data was at `09:`, and read "0 recent rows" as evidence).

