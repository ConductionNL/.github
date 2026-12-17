# ADR-051: Cross-app workflows hand off via canonical semantic primitives

> **Keeps ADR-051; a second document shared this number until 2026-08-26.**
> [Controller methods handle service @throws](adr-105-controller-exception-translation.md) also claimed `ADR-051` and is now **ADR-105**. This document keeps
> the number because the fleet's citations of "ADR-051" overwhelmingly mean it.
> A pre-2026-08-26 citation reading "ADR-051" may still intend ADR-105 — check the
> surrounding sentence.

## Status
Proposed

> Proposed 2026-07-05 (product-owner decision, Ruben). Companion to ADR-048
> (semantic *references*), ADR-041 (cross-app *commands* via events), and
> ADR-022 (apps consume OR abstractions); follows the ADR-045/ADR-047
> precedent of naming OpenRegister the single owner of a fleet capability.
> Implemented by the cross-app change `semantic-object-handoff` (canonical
> home: hydra) plus per-app adoption changes.

## Date
2026-07-05 (proposed)

## Context

Conduction apps are single-purpose and independently installable, sharing the
OpenRegister object foundation. Real workflows do not stop at an app boundary —
they *hand an object over* to the next app in the chain:

1. **Request → case.** pipelinq's KCC/CRM surface takes in `request` and
   `complaint` objects; the municipal follow-up is a case (`zaak`) that procest
   owns end-to-end. Both apps' READMEs have advertised a "Pipelinq Bridge —
   receive requests handed off from Pipelinq CRM as new cases" since before
   2026-06-11 (procest `README.md` "Pipelinq Bridge" feature bullet + mermaid
   `request handoff` edge; pipelinq `README.md` "Procest — case handoff" node).
   **Zero code implements it** — the bridge exists only as marketing. The
   2026-07-05 readiness re-audit confirmed: no controller, no event, no
   listener, no schema annotation on either side.
2. **Quote → contract → invoice.** pipelinq's sales pipeline produces quotes;
   shillinq owns the bookkeeping chain (its `Quote`/`Contract`/`Invoice`
   schemas plus lifecycle). A won pipelinq deal should *become* a shillinq
   quote/contract/invoice — today it is retyped by hand.

Point-to-point bridges are the obvious answer and the wrong one: N apps × M
flows means bespoke REST endpoints, hard-coded slugs, and coupling to whether
the peer app is installed — exactly the phantom-delegation failure mode
ADR-041 documented and gated (gate-27).

Two prior decisions each solve half the problem:

- **ADR-048** solved the *read* direction: a schema property references a
  cross-app object by canonical semantic-type URI, resolved null-safely by
  OpenRegister's `SemanticTypeResolver` (`lib/Service/SemanticTypeResolver.php`
  on OR `origin/development`, shipped by `cross-app-semantic-references`).
  This is **already live end-to-end**: pipelinq `product.vendor` declares
  `referenceSemanticType: "https://openregister.app/ns#Vendor"`
  (`register.d/92-product-supply-master.json`) and resolves to shillinq's
  `Payee` when shillinq is installed, degrading to a disabled explained field
  when it is not.
- **ADR-041** solved the *verb*: cross-app commands are typed
  `IEventDispatcher` events with provenance and a result slot — but it says
  nothing about *what object comes out the other side*. An event alone cannot
  convert a `request` into a `case`: something must decide which installed
  schema is the target, map the fields, link provenance, and audit it.

The missing piece is the *write/convert* counterpart of ADR-048: a canonical
way for an app to say "turn this object into a KIND, and let whichever
installed app implements that kind pick it up."

## Decision

### 1. Handoffs target a canonical semantic KIND, never an app or schema slug

A cross-app handoff is declared and executed against a **canonical semantic
type URI** under the existing OR namespace — e.g. `https://openregister.app/ns#Case`,
`ns#Quote`, `ns#Contract`, `ns#Invoice` — exactly the vocabulary layer ADR-048
established for references (schema.org-first per ADR-011 where a schema.org
type fits; the `ns#` canonical vocabulary where none does). The emitting app
never names procest, shillinq, or a schema slug. Whichever installed schema
*implements* the kind (via its existing `implements[]` / `jsonld.type` /
`x-schema-org` markers, as read by `JsonLdContextService::getImplementedTypes()`
and matched by `SemanticTypeResolver`) is the handoff target.

### 2. OpenRegister owns the handoff/conversion engine

Per ADR-022 there is exactly one implementation, and it lives in OpenRegister:
a **`HandoffService`** layered on the shipped `SemanticTypeResolver`. Executing
a handoff means:

1. **Resolve** the target: the installed schema implementing the requested
   kind (`SemanticTypeResolver::resolve()` — null-safe, RBAC/org-scoped,
   deterministic tie-break, disabled apps excluded).
2. **Convert**: create the target object by applying a **field mapping
   declared in schema annotations** — a new declarative dialect,
   **`x-openregister-handoff`**, on the *source* schema (ADR-031: behaviour as
   schema metadata, not app service classes). The mapping declares the target
   kind, per-field source→target expressions, constants, and ADR-048 semantic
   references to carry across (e.g. the requester stays a semantic ref, not a
   copied blob).
3. **Link provenance**: a typed OR relation source↔target in both directions,
   so the source shows "handed off to …" and the target shows "originated
   from …" without either app knowing the other.
4. **Emit ADR-041 events**: a typed handoff-executed event (provenance +
   source/target identifiers + kind + correlation id) so the consuming app can
   run its intake logic in its own DI context, plus the existing conclusion
   pattern for terminal-state feedback.
5. **Audit**: one immutable OR audit-trail entry on each side recording who
   triggered the handoff, the kind, the mapping version, and the resolved
   target schema.
6. **Post-handoff source update**: the dialect may declare a status/field
   update applied to the source object on success (e.g. `request.status →
   "handed-off"`), executed through OR's normal object write path.

Apps contribute **only annotations and listeners** — never their own
conversion service, queue, or REST bridge.

### 3. Graceful degradation when no provider is installed

When no installed schema implements the target kind, `SemanticTypeResolver`
returns `null` and the handoff is simply **unavailable**: the UI action is
hidden (or the request is parked/queued where the dialect opts into deferral),
the source object keeps working standalone, and nothing throws. This mirrors
ADR-048's disabled-field degradation and keeps every app independently
installable. Installing a provider app later makes existing objects
handoff-able with no migration.

### 4. ADR-022 is strengthened: OR-owned capabilities are exclusive

This ADR also records the owner's hard rule, tightening ADR-022 from "consume
OR abstractions when they fit" to:

> **No app runs its own stack for anything OpenRegister owns. Apps defer to
> OR. An app-local parallel stack is a defect unless an explicit app-local
> exception ADR (per ADR-022's exception clause) says otherwise.**

- The **OR-owned capability list** is ADR-022's abstraction table (registers/
  schemas/objects, RBAC, audit, archival + destruction, mappings, relations,
  tenant boundary, MDM surface per ADR-045, AVG/DSAR workflow per ADR-047,
  approval workflow, workflow engine, notifications, and — with this ADR —
  semantic references *and* handoffs). That table is the authoritative list;
  OR's team keeps it current.
- Every app-local duplication found at HEAD gets exactly two exits:
  **migrate to the OR capability, or write an explicit app-local exception
  ADR** naming the hard requirement OR cannot satisfy. Silence is not an
  option. Known violations at HEAD (2026-07-05):
  - **pipelinq — parallel AVG/DSAR stack** (`lib/Service/Avg/`, 15 services
    incl. `AvgRequestService`, `DeadlineTrackerService`, `RedactionService`,
    plus an `OrGdprBridge` shim) despite OR's shipped `lib/Service/Gdpr/`
    subsystem (DataSubjectRequestService, deadlines, evidence harvest, export
    bundles) and ADR-047 naming OR the owner.
  - **pipelinq — MDM sync-queue store** (`lib/Service/Mdm/SyncQueueService.php`
    + `MdmSyncQueueProcessorJob`) despite ADR-045 giving OR the MDM surface.
  - **procest — app-local archival / e-Depot chain** (5 services:
    `ArchivalTriggerService`, `ArchivalBatchService`,
    `ArchivalSubmissionRetryService`, `EmailArchivalService`,
    `ArchiefEdepotSeedDataService`) despite OR's archival + destruction
    workflow abstraction.
  - **procest — Postgres `search_path` tenant-isolation middleware**
    (`TenantIsolationMiddleware`, `TenantContextMiddleware` et al.) despite
    OR's tenant-boundary abstraction.
- The **mechanical gate** (shipped with this change): gate-23
  (`lint-or-abstraction-anti-patterns.sh`) detects app-local duplication of
  listed OR-owned capabilities via a data-driven capability rule table
  (path / service-name / content heuristics, one row per ADR-022 table row —
  new OR capabilities extend the gate by adding a row, not code), seeded with
  the four HEAD violations above. WARN-first, then BLOCK on the capability
  rules' own bake-in epoch (2026-10-03, `HYDRA_OR_CAPABILITY_GATE_BLOCK_AFTER_EPOCH`)
  per the established pattern. An app-local exception ADR that references
  ADR-022's exception clause and names the affected paths suppresses the
  finding for exactly those paths.

## Vocabulary: canonical kinds under `https://openregister.app/ns#`

The canonical kind vocabulary is the one ADR-048 established. **ADR-048's
schema.org-first rule (via ADR-011) applies unchanged**: a kind is registered
under `https://openregister.app/ns#` only when no schema.org type fits, and an
implementing schema MAY additionally alias a schema.org type through its
existing markers (`implements[]` / `jsonld.type` / `x-schema-org`) — e.g. a
`ns#Invoice` implementer will typically also carry `schema:Invoice`. The
handoff contract, however, is keyed to the `ns#` kind URI, because schema.org
types carry no field-contract semantics.

Registered kinds (contract fields per this change's contract specs —
`specs/handoff-contract-case/spec.md` and
`specs/handoff-contract-order-chain/spec.md`, the canonical definitions):

| Kind | Mandatory contract fields | Optional contract fields | Registered by |
|---|---|---|---|
| `ns#Vendor` | — (reference-only kind; no handoff contract defined) | — | ADR-048 (`cross-app-semantic-references`, live: pipelinq `product.vendor` → shillinq `Payee`) |
| `ns#Case` | `title`, `summary`, `channel`, `source` (engine-filled provenance) | `requester` (ADR-048 semantic reference), `priority` (laag/normaal/hoog) | this ADR (`semantic-object-handoff`) |
| `ns#Quote` | `title`, `counterparty` (semantic reference), `currency` (ISO 4217), `totalAmount`, `source` | `lines` (`{description, quantity, unitPrice}`), `validUntil` | this ADR (`semantic-object-handoff`) |
| `ns#Contract` | `title`, `counterparty` (semantic reference), `currency`, `totalAmount`, `startDate`, `source` (points at the quote-kind object in a chain handoff) | `endDate` | this ADR (`semantic-object-handoff`) |
| `ns#Invoice` | `counterparty` (semantic reference), `currency`, `totalAmount`, `source` (points at the contract-kind object in a chain handoff) | `lines`, `dueDate` | this ADR (`semantic-object-handoff`) |

Implementer-specific fields (case number, zaaktype, invoice number, VAT
treatment, ledger posting, payment state) are deliberately NOT contract
fields — they belong to the implementing app's own intake logic (ADR-041
listener) and lifecycle. New kinds are registered by extending this table via
the same route as ADR-022's abstraction table: a small PR against this file,
alongside a contract spec defining the kind's field set.

## Consequences

### Positive
- The advertised pipelinq→procest bridge and the quote→contract→invoice chain
  become real with **no pairwise coupling**: pipelinq emits `ns#Case` /
  `ns#Quote`; any implementing app consumes. A future zaakafhandelapp could
  implement `ns#Case` and receive the same handoffs with zero pipelinq
  changes.
- One conversion engine, one provenance model, one audit story — verified once
  in OR instead of N times in leaves (the ADR-022 dividend).
- Declarative mappings (`x-openregister-handoff`) are diffable, reviewable
  schema metadata (ADR-031), validated at schema save, and versioned with the
  register.
- Standalone installs keep working; handoff is additive capability, not a
  dependency.

### Negative / risks
- Field mappings live on the *source* schema, so the emitter must know the
  target kind's **contract** (the minimum field set the kind guarantees).
  Kind contracts must therefore be specified centrally (the
  `semantic-object-handoff` change defines `ns#Case` and the
  `ns#Quote`/`ns#Contract`/`ns#Invoice` chain) — otherwise "implements the
  kind" becomes meaningless.
- Ambiguity when several installed schemas implement the same kind — inherited
  from ADR-048; the same deterministic tie-break + WARN applies, and a handoff
  MAY pin a preferred provider in admin config.
- Mapping expressiveness will be pressured (computed fields, lookups). The
  dialect starts minimal (copy, constant, semantic-ref carry-over, template
  concat); anything beyond that is an OR engine change, not an app workaround.
- The strengthened ADR-022 rule forces near-term migration work on pipelinq
  and procest (four named violations). That cost is deliberate and now
  tracked.

## Alternatives considered

- **Point-to-point REST bridges** (the never-built advertised design) —
  rejected: N×M endpoints, hard-couples emitter to consumer's existence and
  slugs, session/auth failure modes for server-to-server calls, and it is
  precisely the phantom-RPC shape ADR-041 banned and gate-27 detects.
- **Shared schemas** (pipelinq and procest both write one `case` schema) —
  rejected: breaks single ownership (whose register? whose lifecycle?),
  couples release cycles, and collides with the global slug namespace
  (see the cross-app schema-slug collision incident). Kinds share *meaning*;
  schemas keep one owner.
- **Event-only without a conversion engine** (raw ADR-041 events, each
  consumer maps fields itself) — rejected: every consumer re-implements
  mapping/provenance/audit, mappings drift per consumer, no degradation story
  when no listener exists, and the emitting app gets no uniform "handed off"
  state. ADR-041 events remain the *notification* layer inside the handoff,
  not the whole mechanism.

## Companion ADRs
- **ADR-048** — semantic *references* (read); this ADR is its write/convert
  counterpart and reuses its resolver and vocabulary.
- **ADR-041** — cross-app commands via events; the handoff engine emits these
  events rather than inventing an RPC path.
- **ADR-022** — apps consume OR abstractions; §4 above strengthens it into an
  exclusivity rule with a migrate-or-exception mandate.
- **ADR-031** — schema-declarative business logic; `x-openregister-handoff`
  is a new dialect in that family.
- **ADR-045 / ADR-047** — precedents for naming OR the exclusive owner of a
  capability surface (MDM, AVG/DSAR).

## Implementation reference
- Cross-app change (canonical home): `hydra/openspec/changes/semantic-object-handoff/`.
- OpenRegister engine change: `openregister/openspec/changes/semantic-object-handoff-engine/` (to be authored from the hydra specs).
- Per-app adoption: pipelinq `semantic-handoff-emit`, procest
  `semantic-case-intake`, shillinq `semantic-invoice-consume`.

## References
- `openregister/lib/Service/SemanticTypeResolver.php` (origin/development) — kind→schema resolution, null-safe, tie-break.
- `openregister/lib/Service/JsonLd/JsonLdContextService.php` — `getImplementedTypes()`.
- `pipelinq/lib/Settings/register.d/92-product-supply-master.json` — live `referenceSemanticType: ns#Vendor` first adopter.
- `procest/README.md` ("Pipelinq Bridge") + `pipelinq/README.md` ("Procest — case handoff") — the advertised, unimplemented bridges this ADR replaces.
- `shillinq/openspec/changes/abstract-order-primitive/proposal.md` — internal schema consolidation the order-chain contract must stay independent of.
