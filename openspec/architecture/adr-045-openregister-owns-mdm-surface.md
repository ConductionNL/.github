# ADR-045: OpenRegister Owns the MDM / Data-Governance Surface

## Status
Proposed

## Date
2026-07-03 (proposed)

## Context

ADR-022 established that apps consume OpenRegister abstractions rather than
reinvent them, and the `2026-06-23-mdm-foundation` change gave OR the MDM
**primitives**: declarative quality scoring (`x-openregister-quality`),
duplicate detection (`x-openregister-dedup`), a similarity calculator, and
on-save materialisation of `qualityScore` / `qualityStatus` onto every object.

Those primitives are the *engine*. They are not the *surface*. The surface —
the steward-facing experience that turns scored objects into governed master
data — is still built per-app. **pipelinq** is the canonical instance: it ships
a full Master Data Management module (`/apps/pipelinq#/mdm/*`) with

- a **Data quality dashboard** (average score, good/fair/poor buckets,
  lowest-quality table, sync-queue health),
- a **Duplicate candidates dashboard** + merge wizard,
- a **Master-entity list** with golden-record detail,
- a **survivorship engine** (`MasterEntityService`) that resolves a golden
  record from trust-tiered source records,
- **trust configuration** (gold/silver/bronze per entity-type + attribute +
  source),
- a **reversible merge** service with an audit log, and
- an **outbound sync queue** (`SyncQueueService` + `MdmSyncQueueProcessorJob`)
  that pushes master-data changes to downstream systems with exponential
  backoff + dead-letter — **which re-implements what OR already provides** via
  `WebhookService` + `WebhookDeliveryJob` + `HookRetryJob`.

Only the scoring/dedup math was moved to OR (`2026-06-23-pipelinq-mdm-consume-or`).
Everything above the math is a per-app rebuild of a generic capability. Left
unchecked, every app that acquires master data (procest, opencatalogi,
softwarecatalog, zaakafhandelapp) will grow its own copy — the exact drift
ADR-022 exists to prevent, one abstraction layer up. MDM is not a pipelinq
feature; it is a property of any register whose schema declares quality and
dedup rules.

## Decision

### OpenRegister owns the generic MDM / data-governance surface

The MDM surface is a **register/schema-scoped OR capability**. Any schema that
declares `x-openregister-quality` and/or `x-openregister-dedup` gets the full
governance surface for free, driven by schema metadata — not by app code.

OR provides, generically and scoped by `(register, schema)`:

| Surface | What it provides |
|---|---|
| **Data Quality dashboard** | Aggregate score, good/fair/poor buckets, distribution, lowest-quality objects — for any scored schema. |
| **Duplicate Candidates dashboard** | Candidate pairs from `DuplicateDetectionService`, with a review + reversible-merge flow. |
| **Master-entity list** | Objects of a schema ordered/filtered by `qualityScore` / `qualityStatus`, with golden-record detail. |
| **Survivorship engine** | Golden-record resolution from trust-tiered sources, **entity-type-agnostic** — configured per schema, not hardcoded to contact/account/product. |
| **Trust configuration** | Per-`(schema, attribute, source)` trust tier + freshness decay, declared as OR config. |
| **Reversible merge + audit** | Snapshot → relink → recompute → audit → reverse, on any OR schema. |
| **Sync / queue health** | Outbound change propagation **built on OR's existing `WebhookService` / `WebhookDeliveryJob` / `HookRetryJob`** — surfaced as a queue-health view. No parallel queue subsystem. |

New MDM schema-declarative extensions (survivorship, trust, downstream targets)
land in OR via its own openspec process and are added to the ADR-022 abstraction
table when stable.

### What a leaf app declares (and nothing more)

A leaf app that owns master data declares **configuration**, in its register
file, and ships **no MDM UI or engine code**:

1. `x-openregister-quality` / `x-openregister-dedup` on the schema (already the
   ADR-022 contract).
2. `x-openregister-survivorship` — the trust-tier resolution config (attributes,
   sources, tiers, freshness) for that schema.
3. Downstream sync targets — declared as OR webhook subscriptions, not an
   app-local queue.
4. Domain-specific *policy* that genuinely has no generic form (e.g. a statutory
   GDPR/AVG right-of-deletion workflow with app-specific notification templates)
   MAY stay app-side, but only under the ADR-022 exception rule with an
   app-local ADR naming the hard requirement.

The steward *navigates to OpenRegister* for the MDM surface; a leaf app links to
it via the deep-link registry rather than re-hosting the views.

### Anti-patterns (review-blocking)

- **App-local MDM dashboards.** Any app shipping a data-quality / duplicate /
  master-entity view for objects living in an OR register. Consume OR's surface.
- **App-local survivorship / golden-record engine.** A `*MasterEntity*` /
  `*GoldenRecord*` / `*Survivorship*` service resolving records OR can resolve
  from `x-openregister-survivorship`.
- **App-local outbound sync queue.** A `*SyncQueue*` schema/service/job that
  re-implements retry + dead-letter delivery OR already provides via
  `WebhookService` + `WebhookDeliveryJob` + `HookRetryJob`.
- **App-local dedup/merge tooling.** A merge wizard or dedup scanner over OR
  objects duplicating OR's duplicate-detection surface.

These extend the ADR-022 anti-pattern family and are detected by the same
`lint-or-abstraction-anti-patterns.sh` gate (gate-23) once the OR surface ships.

## Consequences

### Positive
- **One MDM surface for the fleet.** Every register with quality/dedup rules
  gets governance dashboards, survivorship, and merge without per-app work.
- **No duplicate queue subsystem.** Sync health reuses OR's webhook/retry infra
  instead of a second delivery engine per app.
- **Smaller leaf apps.** pipelinq drops ~15 Vue views/components, a survivorship
  engine, a merge service, and a queue subsystem — replaced by schema config.
- **Cross-app master data.** "Golden record for Jan" resolves identically
  wherever it is consumed.

### Negative
- **OR grows a steward-facing surface**, not just primitives — a larger UI
  footprint and a survivorship engine to own and test.
- **Entity-type-agnostic survivorship is harder than the hardcoded version.**
  Generalising pipelinq's contact/account/product logic into schema-configured
  resolution is the bulk of the work.
- **OR becomes the bottleneck for MDM changes** (the standard ADR-022 trade-off),
  mitigated by keeping the config surface expressive.

### Migration
pipelinq is the **pilot and reference**. Delivery is sequenced as OR changes
(`mdm-surface-api` → `mdm-survivorship-engine` → `mdm-frontend` → GDPR
generalisation) followed by a pipelinq `mdm-consume-or-surface` change that
deletes the app-local MDM surface and replaces it with schema config + a
deep-link. No other app migrates until the OR surface is stable; each gets a
tracked "consume-OR-mdm-surface" issue.

## Related
- **ADR-022** — Apps consume OpenRegister abstractions (this ADR is the MDM-surface
  extension of that principle: from "consume the MDM math" to "consume the MDM
  surface").
- **ADR-031** — Schema-declarative business logic over service classes
  (survivorship/trust/downstream become schema metadata, not app services).
- **ADR-019** — Integration registry / deep-link registry (how a leaf links to
  OR's MDM surface).
- **`openregister/openspec/changes/archive/2026-06-23-mdm-foundation/`** — the
  primitives this surface is built on.
- **`pipelinq/openspec/changes/archive/2026-06-23-pipelinq-mdm-consume-or/`** —
  the earlier, partial move (math only) that this ADR completes.

## Ownership
- The OR team owns the MDM surface + the survivorship/trust/downstream config
  contracts, and keeps the ADR-022 abstraction table current as they stabilise.
- Each app's maintainers own migrating off their app-local MDM code onto schema
  config.
- Hydra reviewers enforce the anti-patterns at code-review time.
