---
name: or-findall-limit-zero-and-nested-filters
description: "OpenRegister findAll(): limit=>0 returns ZERO rows (not unlimited), dot-path nested filters match nothing, and rows are ObjectEntity (not arrays)"
metadata:
  node_type: memory
  type: reference
  originSessionId: f584e432-3024-4494-9693-cc738874b5f4
  modified: 2026-07-30T08:20:35.561Z
  hub: or-gotchas
  visibility: public
---

🔥🔥 **Three OpenRegister `findAll()` semantics that silently kill repair steps / migrations.** All
live-verified 2026-07-24 on the shared 8080 instance (`shillinq` register, schema `Account`, 155 rows).

## 1. `'limit' => 0` means SQL `LIMIT 0` → ZERO rows (NOT "unlimited")

```
findAll(['limit' => 0])  =>   0 rows    (rbac on AND off, both call forms)
findAll([])              => 155 rows    (omitted = ALL rows, no implicit page cap)
findAll(['limit' => N])  =>   N rows    ; 'offset' works, pages disjoint
```

A migration written as `findAll(['limit' => 0])` enumerates nothing, does nothing, and still
reports `0 migrated, 0 skipped, 0 failed` — **green, and dead, on every real instance**. This is
[[orphaned-capability-defect-class]] with a clean summary line on top.
**Fix:** explicit limit/offset batches; never rely on implicit "unlimited".

🔥 **Fleet scale in shillinq alone: 11 repair steps + `OrdersAuditCommand` (~20 call sites) all
carry `limit => 0`** → shillinq#382. ⚠️ Un-deadening them is NOT mechanical: making 11 never-executed
data migrations run for the first time against real financial data on the next `occ upgrade` is a
real risk — fix + live-verify ONE at a time behind a HOLD, exactly like FoldIntoOrder.

## 2. Dot-path filters on nested properties match NOTHING

`findAll(['filters' => ['migratedFrom.key' => $k]])` → **0 rows**, always. Top-level filters
(`['orderNumber' => $k]`) work. An idempotency check built on a nested filter therefore always
answers "not yet done" → **every run re-does everything** (each `occ upgrade` adds a duplicate set
of financial records). Filtering on a top-level field instead is only safe when that field EQUALS
the key — it didn't for `DBAOpdracht`, whose `orderNumber` is prefixed `DBA-`.
**Fix:** read the markers ONCE into a PHP set keyed `schema\0key`; update it after each save so a
single run can't double-write either. No filter dependency, one batched scan instead of N queries.

## 3. Rows are `ObjectEntity` objects — `(array) $row` DESTROYS them

The payload lives in `getObject()`. A blind `(array)` cast yields mangled `"\0*\0prop"` keys, so
every field (including the id) vanishes and rows read as "no stable id".
🔑 **NC's `Entity` base serves getters via `__call()`, so `method_exists($row,'getUuid')` and
`get_class_methods()` report FALSE even though `$row->getUuid()` works.** Probe by CALLING in a
try/catch — never by reflection. (This burned me twice: once writing the normaliser, once writing a
probe whose id extractor silently returned `?` for every row and produced a bogus verdict.)
Same family as the #508 "ObjectEntity as array" bug.

## Two more validation traps when WRITING

- **Explicit `null` fails typed validation**: `Property 'subsidie.regelingArtikel' should be type
  'string' but is 'null'`. An ABSENT optional property is valid; a present null is not. Prune null
  keys before save (lossless — null carries no data).
- **`format: date` rejects a date-time**: `'2026-01-15T00:00:00+00:00'` fails a `date` property.
  Check each target property's declared format; emit `Y-m-d` for `date`, ATOM only for `date-time`.

## 🔑 Why unit tests miss ALL of the above

The test double was **more permissive than the real service**: its `findAll()` ignored
`limit`/`offset`, accepted dot-path filters, and returned plain arrays. Mocks that are more capable
than reality convert live defects into green tests. **Make the double mirror the real semantics** —
after doing so, reintroducing `limit => 0` failed 5 tests instead of 0.

## 🔥🔥 07-25 — the THREE bugs travel together; fixing one EXPOSES the next (shillinq#382 campaign)
Fixing `limit=>0` across shillinq's 11 dead repair steps + OrdersAuditCommand revealed each carried
**all three** defects, stacked so the outer one hid the inner: (1) `limit=>0` → 0 rows [dead read];
(2) once rows flow, `(array) $row` on the ObjectEntity → mangled `"\0*\0prop"` keys → all-null fields
[garbage payload]; (3) idempotency/existence checks filtered on dot-path `migratedFrom.schema`/`.key`
→ matched nothing → non-idempotent (or, for a delete gate, never deleted). **A `limit=>0` sweep is
NEVER just a one-liner** — plan for the cast + dot-path fixes too.
- **Fix pattern that worked**: one shared trait `ReadsSourceRowsInBatches` with `readAllRows()`
  (batched limit/offset, unscoped) + `rowPayload()` (getObject() via try/catch, get_object_vars
  fallback — NEVER `method_exists`, NC Entity uses `__call`). Route every step through it.
- **⚠️ phpcs `CustomSniffs.Functions.NamedParameters`**: internal `$this->` calls need NAMED args
  (`readAllRows(objectService: $x, ...)`), else gate fails. FoldIntoOrder/OrdersAudit disable the sniff
  in-header; new files should use named args, not broaden the disable.
- **Non-destructive live proof** (when source rows are a concurrent session's REAL financial data you
  must NOT mutate): probe `findAll(limit=>0)` count vs `findAll(limit=>200)` count, and clean-key-count
  of `(array)$r` vs field-count of `$r->getObject()`. Proves both fixes live without running the migration.
- **Test doubles were the root enabler**: the fake `findAll()` ignored limit/offset AND supported
  dot-path filters — MORE permissive than reality, so every bug passed green. Make the double literal
  (limit slices, offset slices, dot-path key → matches nothing) and the bug class fails 5+ tests.
- 🔑 A repair step that DELETES (RetireSubsidieSchema) stays HELD even after its bugs are fixed — a
  destructive delete must lag the fold by a release for a rollback window.
- ADR/topology: fixed via shared trait, PRs #387/#388/#389/#390 (dev, dual-remote); prevention gate
  filed hydra#381 (deferred — a concurrent session was actively editing run-hydra-gates.sh; a competing
  PR on that file = conflict). #383 PurchaseOrder `all_of:["1585"]` was **dev-only fossil** (rejected
  allOf build on the shared instance), source clean, root fix = openregister#2047 (merged) — NOT a
  shillinq repair step. See [[or-cross-app-schema-slug-collision]].

## 07-25 — e2e coverage for the #503 order-primitive (PR#393, merged 0c77914c)
`tests/e2e/order-primitive.spec.ts` — 5 live Playwright tests via `OrFixtures` (tests/e2e/workflows/_fixtures.ts):
create OrderPrimitive of each orderType + statutory transition (`verleen`) + **cross-type rejection**
(`approve` refused on a subsidie — the orderType gate). Added `OrFixtures.transition(id,action)` →
`POST /index.php/apps/openregister/api/objects/{id}/transition {action}` (422 on refusal). The 3 backend
scenarios (fold lossless / money units / audit) are occ-only → `@e2e exclude <reason>` in the spec.
🔑 **gate-19 tag format**: covered scenario ref lives IN THE TEST FILE as `// @e2e <spec-name>::<slug>`
(slug = lowercased kebab of the `#### Scenario:` heading); excluded scenario carries `@e2e exclude <reason>`
in the spec block (bare `exclude` = non-compliant). Gate-19 is **diff-scoped on `openspec/specs/`** (canonical,
not change dirs) so a change-dir spec doesn't block the PR. `OrFixtures.missingSchema()` caps at `_limit=1000`
→ false-negative for high-id schemas (OrderPrimitive #5049); prove import by a successful create instead.
🔥 create response: data fields (orderType) are TOP-LEVEL; `@self` is metadata only. NC OR write routes need
the `requesttoken` header (read `data-requesttoken` from an app page) + `OCS-APIRequest:true`.
⚠️ **shared 8080 under a concurrent session = unusable for live e2e**: load avg 31, single object create = 37s,
POSTs drop with `socket hang up`; full 5-test spec 7-8min and flakes even at retries:3 — ALL failures are
timeouts/hang-ups, never wrong assertions (spec passes 5/5 in isolation, cross-type 3/3). Repair-step occ e2e
deferred to a quiet window; `clean-env` throwaway is UNSAFE while a concurrent session has live data (wipes volumes).

## 07-26 — occ isolated-data e2e of the un-deadened steps found 5 MORE downstream defects (PR#395)
Un-deadening a repair step EXPOSES downstream bugs its dead-read had hidden (the mapping/save path never ran).
Seeded isolated rows in EMPTY source schemas → ran the step's `->run()` directly → verified → deleted (safe on a
shared instance; NEVER run steps whose source schema holds the concurrent session's REAL rows — the step processes
ALL rows, not just yours). Found: **RetireCostProjectStep** — (a) never set required `dataType` on AnalyticalDimension
→ every migration failed; (b) `mintCode` produced `CP-<n>` but code must match `^[a-z][a-z0-9-]*$` → slugify to
`cp-<slug>`. **UnifyAnalyticalDimensions** — (c) existence check used `'filter'` (SINGULAR, IGNORED by OR; the key is
`'filters'`) → returned unfiltered rows → every source "already exists" → 0 created; (d) both builders missed required
`dataType`. DelegateSigning + StampJournalType were clean. 🔑 unit tests had ENCODED the buggy behavior (asserted
`CP-` codes) — update them to the corrected output. Real-data steps (GLLine/Administration/ExpenseClaim/…) can't be
isolated-e2e'd on shared 8080 (real rows present) → need a quiet/throwaway instance; `clean-env` UNSAFE (wipes volumes).
⚠️ dual-remote divergence: a concurrent session pushed #516 directly to CODEBERG only → github/codeberg diverged →
merge codeberg/development in, resolve the register.json conflict as a UNION (kept #516's `x-openregister-shareable`
+ version 0.2.0 AND the English title), verify the concurrent change survived, push both. NEVER force.

## 07-26 FINAL TALLY — 8 repair steps live-e2e'd, 6 downstream defects fixed (PRs #395/#396, dev b11edb80)
Un-deadening the steps then running each end-to-end on ISOLATED seeded rows found 6 real defects, all
hidden because the dead-read meant the save path never ran. Steps clean: DelegateSigning, StampJournalType,
BackfillFiscalPeriods, PeriodCloseBackfill, FoldExpensesAndHours(hours path). Steps fixed: RetireCostProject
(missing dataType + invalid CP- code→cp-slug), UnifyAnalyticalDimensions ('filter'→'filters' + dataType×2),
FoldDunning (null-into-typed writeOff→array_filter prune). Order-primitive Playwright spec = PR#393.
🔑 **recurring defect signatures in un-run OR migration steps**: (1) missing REQUIRED target field (dataType);
(2) value pattern mismatch (code `^[a-z][a-z0-9-]*$` vs `CP-`); (3) `'filter'` vs `'filters'` key typo (ignored→
matches all→skips everything); (4) null into a typed optional field (prune before save); (5) `(array)$entity`
(fixed fleet-wide by rowPayload); (6) dot-path nested filter (matches nothing). Grep every un-run step for these.
🔑 **isolate-on-8080 test recipe**: seed rows with a DISTINCTIVE key (unique periodId/projectNumber/uuid) so your
derived output is uniquely cleanable; steps whose real source rows have absent/dangling links skip them
(collateral-free); link fields must be DECLARED on the source schema or OR's magic-mapper silently drops them
(Receipt has claimId NOT projectId → link via the claim; Uren has projectId directly).
⚠️ **deploying dev to the bind-mounted checkout RE-TRIGGERS needsDbUpgrade** every time (installed_version <
deployed version from concurrent bumps) → `occ upgrade` needed to clear + it re-runs ALL repair steps on real
data. On the shared instance the concurrent session's `occ upgrade --no-app-disable` interleaves with yours
(mine EXIT 0, theirs re-triggers maintenance:true) — do NOT run a competing occ upgrade; let theirs finish.
Rematerialise (re-saves full payload of 17 schemas — no PUT-drop since it saves getObject() verbatim) +
MigrateProductVendorMaster (source schemas absent on 8080) are only exercisable via the occ upgrade run, not isolated seeds.

## 07-30 GOAL closeout — check:strict fully green + occ maintenance:repair real-data acceptance (dev 8df711c4)
Driving check:strict + `occ maintenance:repair` to green surfaced two more pre-existing gaps, both fixed (PR#404):
1. 🔥 **psalm exited 2 on 68 UndefinedClass errors** (14 distinct REAL NC34 OCP interfaces psalm can't resolve:
   INotifier, ISystemTag*/TagNotFoundException, Activity\IManager, ITimeFactory, EventDispatcher\GenericEvent,
   Http\Client\IResponse, ICache, ICredentialsManager, Server, Settings\IDelegatedSettings/IIconSection). This
   repo suppresses UndefinedClass ONLY for an explicit `<referencedClass>` allowlist in psalm.xml — new OCP usages
   must be ADDED there or check:strict goes red. Verify each class exists in `lib/public` before allowlisting.
2. 🔥🔥 **`occ maintenance:repair` is the ultimate real-data acceptance for repair steps** — it ran ALL fixed steps
   on real data and caught what isolated seeds couldn't: **Rematerialise failed 173 real re-saves with "Access to
   folder is denied for the acting user"** — re-saving a folder-associated OR object goes through the Files layer
   which checks the ACTING USER's folder ACL; a session-less repair/CLI context has none. Fix = resolve an admin
   IUser + pass `currentUser: $admin` (mirrors FoldIntoOrder, which creates folder-backed objects cleanly). 🔑 a
   repair step that re-saves objects MUST pass currentUser or it silently fail-softs on every folder-backed row.
🔑 the ANSI in psalm output breaks `grep ERROR` — use `--monochrome`. 🔑 phpunit alone ~5min + 5 static tools >10min
→ run static gates and phpunit as SEPARATE background tasks. 🔑 MigrateProductVendorMaster is a no-op by design on
post-migration instances (Product/ProductAttribute/VendorMaster migrated OUT to pipelinq → not in source register →
soft-skip is the CORRECT e2e outcome, not a gap). FoldExpenses cost mappers cast (string)/(float) w/ defaults → no
null-into-typed risk (only the hours path needed a live run; cost path static-safe).

Related: [[or-objectservice-api]], [[or-saveobject-put-semantic-nulls-omitted]],
[[test-through-ui-not-api]], [[shillinq-backlog-closeout-2026-07-22]],
[[or-cross-app-schema-slug-collision]].
