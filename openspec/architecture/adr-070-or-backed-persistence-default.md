# ADR-070: OpenRegister-Backed Persistence Is the Default; Opting Out Requires an Exception ADR

## Status
Proposed

## Date
2026-07-26 (fleet drift sweep)

## Context

The fleet is split into two storage architectures and no ADR governs the
split:

- **OR-backed (the norm)**: softwarecatalog, larpingapp, zaakafhandelapp,
  procest, pipelinq, openbuild, decidesk, hermiq, hrmq, petstore, planix,
  portaliq, scholiq, shillinq — no `lib/Db/` (openconnector even deleted its
  entities entirely and shimmed its old ObjectService with an
  `E_USER_DEPRECATED` forwarder — the model remediation).
- **Fully off-OR**: **doriath** (~35 Entity+QBMapper pairs, 15 schema
  migrations, 0 ObjectService references — rationale: end-to-end encrypted
  secrets vault) and **launchpad** (~30 Entity+QBMapper pairs, ~50
  migrations, OR only as a lazy read in 2 files). Every backend category
  forks along this line: search providers, audit, settings storage, RBAC,
  serialization, export.
- **Partial direct-DB reach inside OR-backed apps**: shillinq uses
  `IDBConnection` in 4 places (CalendarController, ConflictDetectionService,
  Booking/TransactionalGuard, RetireSubsidieSchema); planix carries one
  schema migration; app-versions has a justified `PatMapper` (secrets must
  not live in OR objects).

Consequences observed: doriath and launchpad re-implement audit, RBAC
(launchpad has a 4-layer custom stack), settings storage, search, and
export — precisely the duplication ADR-022 exists to prevent, but ADR-022
assumes OR-backed data and is silent on the opt-out itself.

## Decision

1. **OR-backed persistence is the default for every Conduction app.** A new
   app starts with registers/schemas/objects; `lib/Db/` entities are the
   exception, not a choice.
2. **Opting out (whole-app or per-entity) requires an app-local exception
   ADR** referencing this ADR and naming the hard requirement OR cannot
   satisfy (ADR-022 exception clause mechanics). The ADR must state which
   OR-owned capabilities the app therefore re-implements and how drift is
   bounded.
3. **Recognised exception classes** (still need their ADR written):
   - *Client-side/E2E encryption where the server must not read values* —
     doriath's vault. Deliberate design decision; document it.
   - *Infrastructure/shell apps that must work without the OR foundation
     installed* — launchpad (dashboards/launcher shell). Deliberate design
     decision per product direction (2026-07-27); document it.
   - *Credential material* — secrets/PATs in a local table with NC
     server-side encryption (app-versions `PatMapper`). Legitimate.
   - *High-frequency telemetry counters* where OR object overhead is
     measurably prohibitive — must show the measurement.
4. **doriath and launchpad are off-OR by design** — both are sanctioned;
   the outstanding work is writing their app-local exception ADRs naming
   the rationale and listing which OR-owned capabilities they consequently
   re-implement (audit, RBAC, settings storage, search, export), so the
   drift boundary is explicit and gate-23 can suppress those paths.
5. **Direct `IDBConnection` SQL inside an OR-backed app** requires a
   file-level justification comment + entry in the app's exception ADR
   (transactional guards are the plausible case; convenience queries are
   not).

## Known gaps at HEAD (2026-07-26)

doriath + launchpad: off-OR **by design** (confirmed 2026-07-27) but the
exception ADRs documenting that design are not yet written; shillinq
IDBConnection sites (document or migrate); zaakafhandelapp is OR-backed but
wraps OR wholesale (governed by ADR-022, listed here for completeness of
the storage picture).

## Consequences

- The "which storage am I looking at" question gets a deterministic answer;
  gate-23's capability rules gain a data row keyed on `lib/Db/` presence
  without an exception ADR.
- Writing the two overdue exception ADRs (doriath, launchpad-or-migrate) is
  the immediate follow-up.

## Related
ADR-001 (data layer), ADR-022 (+§Exclusivity), ADR-045/047 (OR-owned
surfaces), openconnector Db deletion (reference remediation).
