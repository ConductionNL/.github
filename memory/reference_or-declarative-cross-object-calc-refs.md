---
name: or-declarative-cross-object-calc-refs
description: "OpenRegister calc engine now resolves cross-object @ref/@aggregate + sha256 declaratively — how to use it, gotchas, and the open operator-filter gap"
metadata:
  node_type: memory
  type: reference
  originSessionId: 58aafd4a-b147-4368-9735-b6ba9515a486
  hub: or-gotchas
  visibility: public
---

OpenRegister's per-object calc engine (`x-openregister-calculations`, JSON-AST, evaluated by the PURE `CalculationEvaluator`, materialised at save time by `CalculationOnSaveListener`) can now reach OTHER objects declaratively, so apps stop needing PHP "guard" services for cross-object derived fields. Shipped this session on `openregister/development`:

- **696af7f67** scalar funcs (`max/min/coalesce/abs/round/year/monthsElapsed`) + seed-object import reads top-level `objects` too (not just `components.objects`).
- **556ee3d47** Extension 1 `@ref` — `lib/Service/Calculation/ReferenceResolver.php`. Schema annotation `x-openregister-references` resolves another object/schema and injects `@ref.<name>` into the payload pre-calc. Two modes: `mode:"relatedObject"` (FK via `field:` = local uuid field) and `mode:"lookup"` (criteria via `filters:`, optional `effectiveDate:{field,op,value}` → newest-applicable row by DESC sort). Read via `{"prop":"@ref.<name>.<field>"}`.
- **e261b727b** Extension 2 `@aggregate` + `sha256` — `lib/Service/Calculation/AggregateReferenceResolver.php`. Annotation `x-openregister-aggregate-refs` runs an aggregation (`metric: count|sum|avg|min|max`, `field`, `filters`, optional `groupBy`) via `AggregationRunner`, injects `@aggregate.<name>` (scalar) or `.<groupKey>` (grouped). New pure op `{"sha256":[<expr>]}`.

GOTCHAS (proven live):
- Calcs reading @ref/@aggregate MUST set `materialise: true` (listener SKIPS non-materialised calcs).
- OR IGNORES string-form `expr`/ternary syntax — express ALL logic in JSON-AST (`if/eq/+/*/round/...`). Many fleet "calcs" with string `expr` silently never computed.
- New annotation keys MUST be in `Schema::ANNOTATION_VOCABULARY` or they're dropped on import (registered for both already).
- Snapshot semantics: cross-object values are save-time snapshots, STALE until re-save. `occ openregister:rematerialise-calculations` refreshes.
- Filter tokens: `@self.<field>` (top-level user field OR @self.* metadata), `{"year":"@self.dateField"}`, literals. Resolver is RBAC/tenant-scoped, read-only (no event dispatch → no recursion), failure→null+warning (never fatal).
- Push to Codeberg flaky (504/hung-up): `git config http.version HTTP/1.1` + `http.postBuffer 1048576000`, retry — cleared it every time this session. Force-push guard blocks `reset --hard origin/<shared>`; land via fresh worktree off origin + cherry-pick, or clean FF.

OPEN GAP (deferred — would be "Extension 3"): the filter DSL (`resolveToken` in both resolvers) only does equality + `@self.*` + `{year}`. NO operator criteria (`ne/notNull/gt/lte/...`) because `findAll`/AggregationRunner filter-dialect operator support is uncertain. Blocks correct `UrenRegistratie.utilizationPercent` (billable filter ignored → returns ~100) and ZzpDeduction.ytdQualifyingHours (category!='excluded'). Those stay as guards until built.

APPLIED in shillinq (cff04fda, `guards-to-declarative-calc-refs`): converted MileageEntry/PerDiem/Receipt/ZzpDeduction rate lookups → @ref; DepreciationSchedule FixedAsset → @ref relatedObject; utilizationPercent → @aggregate; Account.emuAggregationHash → @aggregate+sha256. Live byte-exact: PerDiem dailyRate=125, Account sha256. KNOWN MESS: `ZzpDeduction` is ALSO redefined in `lib/Settings/register.d/add-shillinq-bookkeeping-operations.json` which imports AFTER the canonical register → overlay shadows the canonical @ref edit at import (harmless, but ZzpDeduction conversion is live-inert until overlay reconciled). Now-dead guard candidates (follow-up code deletion, confirm call-graph-dead first): RateCardResolver, OssRateResolver, RetainerResolver, EmuCalculator hash helper. ComplianceReport folds stay guards (legit ADR-031 exception). See [[universal-in-app-editing-adr041-2026-06-18]] for the broader declarative-first push.
