# ADR-092: Retire the classic OpenConnector ingestion dialect in favour of OpenRegister's Flow engine

## Status

Proposed

## Date

2026-08-16

## Context

OpenConnector shipped a classic ingestion dialect — `Source`, `Mapping`,
`Synchronization`, `Job` entities — that predates ADR-065's flow-engine
unification. `flow-engine-unification` already dropped OpenConnector's own
database tables; the four classic entities now live as OpenRegister objects
instead, stored in register `openconnector` (id 65), schemas `source` /
`mapping` / `synchronization` / `job`. That migration moved *storage*, not
*execution model* — the classic dialect's runtime semantics (per-page fetch,
contract-keyed upsert, hash-based change detection, cron-driven `Job` runs)
are untouched, and nothing in the fleet has yet declared that dialect retired.

OpenConnector already ships two bridge Flow nodes so a Flow can reach the
classic runtime:

- `openconnector.source-call` — `lib/Flow/SourceCallNode.php`
- `openconnector.synchronization-run` — `lib/Flow/SynchronizationRunNode.php`

`synchronization-run` is an opaque monolith wrapper: it invokes the existing
`Synchronization` runtime as one black-box step inside a Flow, not a
Flow-native decomposition of what that runtime does. A Flow that calls it gets
orchestration (trigger, retry, logging) around the classic engine, not
replacement of it.

No existing OpenRegister openspec change — `flow-engine-unification`,
`or-flow-migrate-definitions`, `flow-sync-decomposition`, or
`flow-parity-mapping-and-webhooks` — declares a retirement timeline or a
consumer-app list for the classic dialect. This ADR is the first place that
commitment is made.

### The real blocker

`openregister/openspec/changes/flow-sync-decomposition/` is the change that
would let a Flow do per-page fetch, contract-keyed upsert, and hash-based
change detection the way `Synchronization` does today, natively as Flow nodes
rather than through the monolith wrapper. As of 2026-08-16 it has only
`proposal.md` and `design.md` — **no `tasks.md`**, i.e. zero implementation
plan. Its own proposal text says `synchronization-run` must stay "deprecated,
until the decomposed set is proven — deleting it first would strand every
existing sync." Decomposition has not started.

### Consumer-app inventory (fleet grep, apps-extra/ checkouts, 2026-08-16)

| App | Dependency | Evidence |
| --- | --- | --- |
| **spectr** | Heaviest by far — 25 sources/mappings/synchronizations + 16 jobs | `connectors/*.json` bundle configs |
| **openbuild** | 1 in-flight feature (`schedules-editor` change) | calls `GET /apps/openregister/api/objects/openconnector/synchronization` |
| **scholiq** | 2 handlers | `DataExchangeRunHandler.php` + `TimetableImportHandler.php`, both call `POST /apps/openconnector/api/sources/{name}/run` |
| **pipelinq** | 1 call site | `BlastForm.vue` calls `GET /apps/openconnector/api/sources?type=email,sms` |
| **zaakafhandelapp** | Unconfirmed | Sample JSON captures reference live mapping ids from a municipality environment — documentary evidence only, not found in this checkout. Verify in production. |

No dependency found in: docudesk, nldesign, larpingapp, portaliq, decidesk,
doriath, hermiq, concurrentie-analyse.

## Decision

1. **The classic OpenConnector ingestion dialect is retired fleet-wide.**
   Source / Mapping / Synchronization / Job entities (register `openconnector`
   id 65, schemas `source` / `mapping` / `synchronization` / `job`) and the
   REST endpoints that operate on them directly are superseded by
   OpenRegister's native Flow engine (ADR-065). No new app may adopt the
   classic dialect after this ADR is accepted.

2. **Policy target retirement date: 2026-08-31.** This date is a decision
   checkpoint, not a cutover-complete date — see Risks. It commits the fleet
   to: this ADR filed and locked (step 1 below), and `flow-sync-decomposition`
   carrying a real, scoped `tasks.md` with implementation under way,
   prioritized as the critical path, by that date.

3. **`synchronization-run` stays deprecated-but-present until decomposition is
   proven.** It is not deleted, hidden, or discouraged from new use before
   `flow-sync-decomposition` ships a decomposed alternative that has passed
   parity verification against spectr's syncs. Deleting it first strands
   every existing consumer.

4. **spectr is the pilot.** It is the heaviest consumer (25
   sources/mappings/synchronizations, 16 jobs) and therefore the most
   convincing proof that decomposition preserves parity — contract-keyed
   upsert, pagination, and hash-dedup, migrated one tendril at a time rather
   than as a single cutover.

5. **Register 65 and the classic dialect are removed only after every
   consumer is confirmed off it.** Removal is a fleet-wide gate, not a
   per-app decision — a single stranded consumer blocks it.

## Consequences

- The fleet now has a single documented ingestion mechanism to build against
  going forward: OpenRegister Flow. New integration work should target Flow
  nodes, not the classic dialect, from this ADR's acceptance date.
- `flow-sync-decomposition` becomes a load-bearing dependency of this ADR.
  Until it has a real `tasks.md`, the 2026-08-31 date is a decision-lock
  milestone only — see Risks.
- spectr, as pilot, absorbs the first migration risk and the first real
  parity-verification effort. Its 25 sync definitions are the proving ground
  before the four light consumers move.
- openbuild, scholiq, pipelinq each carry 1-2 call sites — low migration risk
  once Flow-side primitives exist, and can move in parallel with each other.
- zaakafhandelapp's dependency is unconfirmed in-repo; it must be verified in
  its production environment before the fleet-wide removal step can proceed.
- Register `openconnector` (id 65) and its four schemas stay live and
  supported until the last consumer moves off — no forced early cutover.

## Sequencing / dependencies

1. **File this ADR** (this proposal) — locks the decision and the target.
2. **`openregister`: `flow-sync-decomposition` gets a real `tasks.md`**,
   scoped tightly to what spectr's syncs actually need (not a generic
   rebuild). Being authored in parallel as a separate change; this ADR
   references it as a dependency by change slug `flow-sync-decomposition`.
3. **Pilot on spectr** — migrate its 25 sync definitions once decomposition
   lands, verify parity per-tendril (contract-keyed upsert, pagination,
   hash-dedup) before calling any tendril done.
4. **Migrate the four light consumers** — openbuild, scholiq, pipelinq,
   zaakafhandelapp. Each is 1-2 call sites, low risk, and can happen in
   parallel once the Flow-side primitives exist. zaakafhandelapp's dependency
   must be confirmed in production first.
5. **Remove the classic dialect / register 65 fleet-wide** only after all
   consumers are confirmed off it.

## Risks

- **The 2026-08-31 date is not an achievable cutover-complete date.**
  `flow-sync-decomposition` has no implementation plan as of this ADR's
  filing — 15 days is not enough to design, build, and parity-verify a
  decomposed Flow-native replacement for `Synchronization`'s per-page fetch /
  contract-keyed upsert / hash-based change detection. Treating 2026-08-31 as
  "migration done" would be a false status. What IS achievable by that date:
  this ADR filed and the decision locked, and `flow-sync-decomposition`
  scoped with a real `tasks.md` and implementation started. Anyone reporting
  fleet-wide retirement complete by 2026-08-31 should be read as reporting
  the wrong milestone.
- **Premature deletion of `synchronization-run` strands every existing
  sync.** This is why Decision 3 makes deprecated-but-present a hard rule
  until decomposition is proven, not a soft preference.
- **zaakafhandelapp's dependency is unverified.** If production has a live
  dependency this checkout doesn't show, the fleet-wide removal step (5)
  cannot proceed without either migrating it or getting positive
  confirmation it has none.
- **spectr's 25-definition pilot is the load-bearing proof.** If parity
  verification surfaces gaps in `flow-sync-decomposition`'s design partway
  through the pilot, the light-consumer migrations (step 4) should not start
  until those gaps are resolved — starting them in parallel on an unproven
  decomposition risks migrating four apps onto a still-changing target.

## Related

- ADR-065 (Flow engine and canvas) — the replacement engine this ADR retires
  the classic dialect in favour of.
- `openregister/openspec/changes/flow-engine-unification` — dropped
  OpenConnector's own DB tables; the classic entities now live as OpenRegister
  objects (register 65).
- `openregister/openspec/changes/flow-sync-decomposition` — the dependency
  that must gain a real `tasks.md` before the classic dialect can actually be
  retired; referenced by change slug throughout this ADR.
- `openregister/openspec/changes/or-flow-migrate-definitions` and
  `flow-parity-mapping-and-webhooks` — adjacent Flow-migration changes that do
  not themselves declare a classic-dialect retirement timeline.
