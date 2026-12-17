# ADR-058: Bounded Object Queries (OpenRegister findAll/searchObjects)

## Status
Proposed

## Date
2026-07-07

## Context

The performance lens of the 2026-07-07 fleet sweep found one dominant defect
class: **unbounded reads of ever-growing OpenRegister registers**. The root
cause is an OR footgun — `ObjectService::findAll()` / `searchObjects()` treat a
missing `limit` as *no `LIMIT` clause at all* (confirmed via
`openregister/lib/Db/MagicMapper/MagicSearchHandler.php` — `setMaxResults(null)`),
not as a safe default page size. Every consuming app that forgets `_limit`
issues a full table scan. Confirmed instances at HEAD:

- **decidesk** (HIGH) — `AuditLogService::append()` reloads the **entire**
  hash-chain (`findAll(limit:10000)`) on **every audit write** just to read the
  last row's hash; O(n) per write, and integrity silently breaks past 10k rows.
- **softwarecatalog** (HIGH) — 25 of 29 `searchObjects()` call sites set no
  `_limit`; `UserProfileUpdatedEventListener` scans the whole contact-person
  table on every NC profile-update event.
- **procest** — `ArchiefController::auditLog()`/`batchAuditEvents()` fetch the
  entire audit register with no limit, then filter in PHP with `str_contains`
  (137 `searchObjectsAsArrays` sites, many unbounded).
- **hermiq** — `AnalyticsService::computeAnalytics()` reads every org's
  `action='run'` audit rows instance-wide on every `AnalyticsController::index()`
  hit, filtering to the caller's tenant only afterward in PHP (also a tenancy
  leak in the making).
- **pipelinq** — `BerichtenboxAdminController::stats()` unbounded `findAll()`
  every request.
- **docudesk** — `PolicyRetroactiveService`/`PolicyMatchService` unbounded
  `findAll()` with PHP-side filtering.
- **larpingapp** — `EventsController::buildRunsheetContext()` scans the whole
  character + player registers to render one event's PDF.
- **launchpad** — people-widget unbounded user scan (per sweep).

This is not per-app carelessness so much as a missing platform guardrail:
nothing forces a limit, and nothing flags its absence.

## Decision

### 1. OpenRegister applies a safe default page size
`ObjectService::findAll()`/`searchObjects()` MUST apply a bounded default
(proposed: 100, matching the API's default page size) when no explicit `limit`
is supplied, rather than emitting an unbounded query. A caller that genuinely
needs "all rows" MUST pass an explicit sentinel (e.g. `limit: 0` documented as
unbounded, or an explicit large cap) so the intent is visible and greppable.
This is the highest-leverage fix — it neutralizes the whole class at the source.

### 2. Consuming apps pass explicit limits on list/stat/aggregate paths
Any endpoint or listener that reads a register to produce a count, stat,
histogram, or list MUST pass an explicit `_limit`/`_offset` (or use OR's
declarative aggregations per ADR-031/036 — the correct fix for count/histogram
widgets, cross-referenced from the 2026-07-07 code review's
`dashboard-consume-or-aggregations` class). "Read the whole register and reduce
in PHP" is forbidden for anything that grows unboundedly (audit trails, event
logs, contacts).

### 3. Tail-reads don't reload the chain
Append-only structures (audit hash chains) MUST read only the tail row they
need (indexed `ORDER BY … DESC LIMIT 1`), never `findAll` the whole chain — the
decidesk pattern is the anti-pattern of record and likely recurs in any app on
the shared audit-trail store.

### Enforcement
- New hydra gate `unbounded-object-search`: flags `findAll(` / `searchObjects(`
  / `searchObjectsAsArrays(` call sites in `lib/` whose argument array has no
  `limit`/`_limit` key and no adjacent `// unbounded: <reason>` annotation.
  Diff-scoped per ADR-020.
- Once Decision 1 ships in OR, the gate downgrades unannotated calls from "bug"
  to "confirm you want the default page size" — but the annotation requirement
  stays so intent is explicit.

## Consequences

- Per-app remediation changes already written this sweep: decidesk
  `audit-log-chain-tail-hash`, softwarecatalog
  `bound-unbounded-searchobjects-scans`, procest
  `performance-hardening-audit-log-and-boot`, hermiq
  `analytics-unbounded-audit-scan`, pipelinq
  `berichtenbox-admin-stats-pagination-and-tests`, larpingapp
  `larpingapp-runsheet-scoped-cast-query`, launchpad
  `fix-people-widget-unbounded-user-scan`, doriath `bound-fuzzy-secret-search`,
  zaakafhandelapp `optimize-klanten-search-and-bundle-trim`.
- Decision 1 is a one-line-of-policy, real-code change in OR that retroactively
  bounds every current and future offender; it is the single most valuable item
  in this ADR. Its own OR change should audit callers relying on today's
  unbounded behaviour before flipping the default.
- The hermiq case shows the perf bug and a tenancy leak are the same code smell
  — bounding the query and scoping it to the tenant land together
  (cross-reference ADR-055 `TenantScopedObjectService`).
