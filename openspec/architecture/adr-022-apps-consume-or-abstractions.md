# ADR-022: Apps Consume OpenRegister Abstractions

## Status
Accepted

## Date
2026-04-23 (proposed) — 2026-05-03 (accepted; promoted after the
OR-abstraction audit confirmed this is already operating policy and
that the per-app `adr-000` files in procest and pipelinq are the
duplicate-ADR pattern this ADR was written to prevent).

## Context

Conduction maintains ~13 Nextcloud apps (decidesk, docudesk, pipelinq, procest, opencatalogi, openconnector, launchpad, larpingapp, shillinq/budgetq, zaakafhandelapp, nldesign, softwarecatalog, and the in-flight idea apps). Each app needs features that overlap heavily: objects with schemas, role-based access, audit trails, archival/retention policies, mapping/transformation, relation management, sidebar tabs with notes/tasks/files, dashboard widgets, integrations with NC-native and external services.

OpenRegister has grown into the **foundation** that provides these as shared abstractions: registers, schemas, objects, RBAC, audit-trail-immutable, archival-destruction-workflow, mappings, relations, object-interactions, and — with ADR-019 — a pluggable integration registry.

When a new app is built (or an existing app evolves), its authors face a choice: consume OR's abstraction, or build a parallel mechanism in-app. The "parallel mechanism" path is attractive at first — it's self-contained, it can be tweaked without coordinating with OR, and it avoids adding a dependency. But every instance observed so far has produced the same end state over time:

- **Duplicate data models** (an app-local Person vs OR contacts; an app-local AccessRule vs OR RBAC).
- **Drift** — app-local audit trails stop tracking things OR's audit does (replayable ordering, hash chains, retention-aware purge).
- **Missed features** — an app that rolled its own "linked files" sidebar never gets calendar/deck/polls/maps/collectives when OR adds them to the integration registry.
- **Impossible cross-app queries** — "show me all cases assigned to Jan across all Conduction apps" requires the contact linkage to be uniform.
- **Duplicate ADRs** — app-local ADRs restating what OR's already decided, then drifting.

ADR-019 codified the **mechanism** for one specific class of abstraction (integrations). This ADR codifies the **principle** that generalises: when OR has an abstraction that fits, apps consume it rather than reinvent.

## Decision

### Apps consume OpenRegister abstractions over local duplication

When an app needs functionality that OR already provides as an abstraction, the app MUST consume the OR abstraction. Rolling a parallel implementation in-app is not permitted unless explicitly justified (see "exceptions" below).

### What counts as an "OR abstraction"

Any capability exposed by OpenRegister that has a contract, a public API, and is documented as reusable. The current list (non-exhaustive):

| Abstraction | What it provides |
|---|---|
| **Registers + schemas + objects** | Versioned typed entities with validation, queries, events |
| **Authorization RBAC** | Role + scope + object-level permissions, per-schema and per-property |
| **Audit trail (immutable)** | Append-only hash-chained event log per object |
| **Archival + destruction workflow** | Retention classification, archival, purge — aligned with Archiefwet |
| **Mappings** | Cross-system transformation between source + target schemas |
| **Relations** | Typed links between OR objects |
| **Object interactions** (`object-interactions` spec) | Files, notes, tasks, tags, audit per object — the built-in part of the integration registry |
| **Integration registry (ADR-019)** | Pluggable NC-native + external integrations with tab+widget parity |
| **Audit hash chain** | Cryptographic verification of audit event order |
| **Content versioning** | Snapshot/restore of object states |
| **Deep link registry** | Cross-app navigation with stable object references |
| **TMLO metadata** | Dutch-gov metadata vocabulary compliance |
| **MCP discovery** | AI-agent discovery endpoint for all OR-backed capabilities |
| **Events + webhooks** | CloudEvents over NC's event dispatcher |
| **Schema declarative extensions** (`x-openregister-{lifecycle, aggregations, calculations, notifications, relations, widgets}`) | Behaviour declared as schema metadata in the app's register file instead of written as service classes — state machines, aggregations, derived fields, notifications, declarative relations, dashboard widgets. See ADR-031 for the keep-vs-migrate table and enforcement contract. |
| **Approval workflow** (`approval-workflow`) | Multi-step approval chains (parafering, sign-off, review boards) bound to OR objects via `x-openregister-approval` schema metadata. Replaces app-local `*ApprovalChain*` / `*Parafeer*` services. See `openspec/changes/consume-or-approval-workflow-fleet-wide/` for the fleet rollout; Dossiq + Filinq are the resolved pilots. |
| **Workflow engine** (`workflow-engine`) | Generic object state machines declared via `x-openregister-lifecycle`, executed by OR's transition runtime. Replaces app-local `*StatusTransition*Service` / `*WorkflowEngine*` classes. See `openspec/changes/consume-or-workflow-engine-fleet-wide/`. |
| **Tenant boundary** (`tenant`) | First-class tenant scope on objects + per-tenant query filtering middleware. Replaces app-local `Tenant*` schemas/services/middleware. See `openspec/changes/consume-or-tenant-fleet-wide/`. |
| **Optional integrations** (`optionalIntegrations` manifest field + `CapabilityProviderInterface`) | Apps advertise the integration capabilities (`workflow-engine`, `signing-provider`, `pdf-export`, `ocr-engine`, `geocoding`) they would *use if present*; OR's capability registry resolves providers at runtime + the nc-vue `<CnIntegrationGate>` component degrades gracefully when none is installed. See `openspec/changes/optional-integration-pattern/`. |
| **Shared PDOK adapter** (Integriq) | Single fleet entry point for the Dutch `api.pdok.nl` geo/BAG services. Apps consume the PDOK adapter via Integriq rather than fetching `api.pdok.nl` directly. See `openspec/changes/shared-pdok-via-openconnector/`. |
| **Semantic references** (`cross-app-semantic-references`) | Cross-app object references declared by canonical semantic-type URI (`referenceSemanticType`, ADR-048), resolved null-safely by OR's `SemanticTypeResolver` against whichever installed schema `implements` the kind, degrading to a disabled explained field when none does. Replaces app-local cross-app lookup/resolver shims and duplicated master-data schemas. See `openregister/openspec/changes/cross-app-semantic-references/`. |
| **Semantic handoffs** (`semantic-object-handoff-engine`) | Cross-app object conversion targeting a canonical kind URI (ADR-051): the `x-openregister-handoff` dialect + OR `HandoffService` resolve the implementing schema, map fields via the target's `handoffContract` binding, link provenance both ways, audit both sides, and emit ADR-041 events. Replaces app-local point-to-point bridges, conversion services, and cross-app REST endpoints. See `hydra/openspec/changes/semantic-object-handoff/` + `openregister/openspec/changes/semantic-object-handoff-engine/`. |

New abstractions land in OR via its own openspec process. When they're merged, this ADR's list updates.

### Exclusivity — strengthened by ADR-051 §4

ADR-051 §4 tightens this ADR from "consume OR abstractions when they fit"
into a hard rule: **no app runs its own stack for anything OpenRegister owns
(the table above is the authoritative capability list). An app-local parallel
stack is a defect unless an explicit app-local exception ADR — per this ADR's
exception clause below — says otherwise.** Every duplication found at HEAD
gets exactly two exits: **migrate to the OR capability, or write the
exception ADR** naming the hard requirement OR cannot satisfy; silence is not
an option. Known violations at HEAD (2026-07-05), each with a
migrate-or-exception-ADR disposition (tracked under ADR-051 §4):

- **pipelinq — parallel AVG/DSAR stack** (`lib/Service/Avg/`, 15 services incl. `AvgRequestService`, `DeadlineTrackerService`, `RedactionService`, plus the `OrGdprBridge` shim) duplicating OR's `lib/Service/Gdpr/` subsystem (ADR-047) → migrate or exception ADR.
- **pipelinq — MDM sync-queue store** (`lib/Service/Mdm/SyncQueueService.php` + `MdmSyncQueueProcessorJob`) duplicating the OR MDM surface (ADR-045) → migrate or exception ADR.
- **procest — app-local archival / e-Depot chain** (`ArchivalTriggerService`, `ArchivalBatchService`, `ArchivalSubmissionRetryService`, `EmailArchivalService`, `ArchiefEdepotSeedDataService`) duplicating OR's archival + destruction workflow → migrate or exception ADR.
- **procest — Postgres `search_path` tenant-isolation middleware** (`TenantIsolationMiddleware`, `TenantContextMiddleware` et al.) duplicating OR's tenant boundary → migrate or exception ADR.

### The positive case — how to consume

1. **Use OR's PHP service via DI injection.** Don't wrap it in an app-local service that adds nothing. Thin adapters are fine; duplication isn't.
2. **Register for OR's extensibility points.** The integration registry takes DI-tagged providers (ADR-019). RBAC takes scoped role definitions. Audit takes event listeners. Apps extend through these points, not by building parallel machinery.
3. **Follow OR's schemas when OR has a schema.** If OR already defines a `contact` or `case` or `organisation` model, an app using those concepts MUST reuse the OR schema and its register — not a local copy with the same-ish fields. Canonical example: the **OR `addresses` register** (PostalAddress schema, schema.org-aligned, BAG-identifier aware) defined in `openspec/changes/shared-pdok-via-openconnector/specs/or-addresses-register/`. Apps that need Dutch address resolution MUST read/write through OR's addresses register via the `openconnector-pdok-adapter` (one ADR-019 connector for the whole fleet), not via their own frontend-only `pdokService.js` shims.
4. **Call OR's REST API from the frontend via `@conduction/nextcloud-vue`.** The shared library wraps OR's API; apps that bypass it and call OR's raw endpoints re-solve problems the shared lib already solved.

### Prefer integration leaves over rebuilding NC-app features

The integration registry (ADR-019) ships **leaves** — tabbed widgets that surface a Nextcloud (or external) app's data on an OR object's detail page, placed declaratively via the app manifest (ADR-024). A leaf gives an app a whole feature (a calendar, a kanban board, a form builder, a map) for the cost of one manifest entry.

**Rule: before building a feature whose concept maps to a leaf, the app MUST consume the leaf** — place its widget on the relevant object detail page via the manifest — rather than building a parallel data model, UI, or service. Building in-app is permitted only under a documented exception (below).

This is the single most-violated form of this ADR: the fleet audit (2026-05) found pipelinq rebuilding kanban/forms/automation/wiki, procest rebuilding a full Leaflet/PDOK map stack + appointment scheduler + mail client, and decidesk's p4 services duplicating talk/deck/collectives/analytics — every one of which already exists as a leaf.

**Leaf catalogue** (concept → Nextcloud app → leaf id). Look up the concept before building:

| Concept | Nextcloud app | leaf id |
|---|---|---|
| meetings / events | Calendar | `calendar` |
| people / organisations | Contacts | `contacts` |
| mail | Mail | `email` |
| chat / conversations | Talk | `talk` |
| links / bookmarks | Bookmarks | `bookmarks` |
| knowledge / wiki pages | Collectives | `collectives` |
| articles / external wiki | XWiki | `xwiki` |
| locations / geo | Maps | `maps` |
| images / gallery | Photos | `photos` |
| kanban / cards / boards / tasks | Deck | `deck` |
| voting (informal) | Polls | `polls` |
| sharing | core sharing | `shares` |
| history feed | Activity | `activity` |
| reports / charts | Analytics | `analytics` |
| costs / expenses | Cospend | `cospend` |
| automation / workflow rules | Flow (workflowengine) | `flow` |
| surveys / forms | Forms | `forms` |
| hours / time tracking | TimeManager | `time-tracker` |
| work packages / projects | OpenProject | `openproject` |

This table and ADR-019's leaf list must stay in sync — when OR adds a leaf, append a row here.

**Exceptions — when building the feature in-app is justified.** The leaf must genuinely fail a *hard* requirement, and the exception MUST be recorded in the app's own ADR naming that requirement. Worked examples from the audit:

- **Statutory / secret-ballot voting** (decidesk `VotingService`/`QuorumService`/`LiveDecisionService`): legal quorum, HMAC secret ballots, weighted/proxy votes, ORI publication. The Polls leaf fits only *informal* straw polls.
- **CMMN/ZGW case workflow engine + parafering e-signature** (procest): zaakgericht-werken semantics the Flow leaf does not model.
- **ORI / Popolo publication** (decidesk): a statutory open-government data model, not an object tab.
- **Fictional in-game currency** (larpingapp gold/silver/copper): not real money — not Cospend.
- **Public-facing CMS** (opencatalogi Pages/Menus/Themes): anonymous web rendering, not an authenticated object detail tab.
- **PDF / ZIP document generation** (docudesk, opencatalogi): no leaf exists; Filinq is the partner service.

### Anti-patterns

These have all been observed and should be treated as review-blocking:

- **Parallel link tables.** An app creating its own `{app}_email_links` / `{app}_contact_links` table when OR's integration registry already provides the equivalent via `openregister_*_links`. (Observed via Decidiq's initial CalDAV plan using `X-DECIDESK-*` properties duplicating OR's `X-OPENREGISTER-*` mechanism.)
- **App-local schema validators.** An app writing its own JSON schema validation when OR already validates against the schema it owns.
- **Home-grown audit trails.** An app writing to a private events table instead of OR's audit trail for actions on OR-owned objects.
- **App-local RBAC on OR objects.** An app defining its own role/permission scheme for objects that live in OR's register.
- **Duplicate sidebar tab systems.** An app registering its own object-sidebar tabs outside the integration registry (ADR-019).
- **App-local "linked bookmarks/files/notes/..." that mirror an OR integration.** If OR has an integration for it, the app consumes it.
- **Duplicate ADRs.** An app-local ADR restating an org-wide ADR. The stale copies of `adr-004-frontend.md` in app repos (removed 2026-04-19) are the canonical example.
- **Home-grown approval chains.** An app shipping `*ApprovalChain*` / `*Parafeer*` / `*SignRequest*` schemas or services that re-implement OR's approval-workflow abstraction. Resolved examples: Dossiq's parafering (now consumes OR via `migrate-parafering-to-or-approval-workflow`) + Filinq's signing (`migrate-signing-to-or-approval-workflow`).
- **App-local workflow engines.** An app shipping `*StatusTransition*Service` / `*WorkflowEngine*` classes for OR-owned objects when `x-openregister-lifecycle` + OR's transition runtime already cover the use-case.
- **App-local RBAC / authorization services on OR objects.** An app defining `*Permission*Service` / `*Authorization*Service` classes that gate access to objects living in an OR register. Covered by ADR-005 + the `consume-or-rbac-fleet-wide` umbrella.
- **App-local tenant middleware.** An app shipping `Tenant*` schemas / services / middleware to scope OR objects per tenant — OR's tenant boundary abstraction does this once for the fleet.
- **Direct `api.pdok.nl` calls outside Integriq.** Any PHP / JS / Vue file in an app that hits `api.pdok.nl` directly instead of going through the shared PDOK adapter (Integriq).

**Mechanical gate.** All of the above are detected by `lint-or-abstraction-anti-patterns.sh`, which since 2026-08-03 ships in the `conduction/hydra-gates` package (it is no longer in hydra) and is wired into that package's runner (gate-23) and into `run-quality.sh`. The script ships in **WARN mode** for the first 90 days post-acceptance of each umbrella, then auto-switches to **BLOCK mode** on the bake-in epoch (configurable via `HYDRA_OR_GATE_BLOCK_AFTER_EPOCH`). Per ADR-051 §4 the script additionally carries a **data-driven OR-owned-capability rule table** (one row per abstraction-table capability: path / service-name / content heuristics — e.g. `lib/Service/Avg/*`, `*SyncQueue*`, `Archival*Service`, `Tenant*Middleware` + `search_path` usage) so app-local duplication of any listed capability is flagged mechanically; new capabilities extend the gate by adding a data row, not code. Those capability rules have their own bake-in epoch (`HYDRA_OR_CAPABILITY_GATE_BLOCK_AFTER_EPOCH`, default 2026-10-03) and honour the exception path: an app-local ADR under `openspec/architecture/` that references ADR-022 and names the affected paths suppresses the finding for exactly those paths.

### Exceptions (when an app may build a parallel mechanism)

A parallel mechanism is acceptable only when one of the following is true, **and documented in an app-local ADR that references this ADR and justifies the divergence**:

1. **Fundamentally different domain requirements.** The app's use-case has constraints OR can't satisfy (e.g., sub-millisecond latency, append-only write with no read, special encryption-at-rest keys per tenant).
2. **OR is blocked on a dependency the app can't wait for.** Time-sensitive delivery where adding the feature to OR would push out 3+ months, and the app ships its own interim solution with an explicit migration plan.
3. **Prototype / spike.** Temporary local code with a written sunset date (max 90 days) and an owner.

Every exception requires an app-local ADR. "We didn't know OR had this" is not an exception.

### Enforcement

- **Code review gate.** Reviewers reject PRs that duplicate an OR abstraction without an explicit ADR-backed justification.
- **Specter's spec generation** surfaces applicable OR abstractions in each app's context brief (ADR-019 already flows in via `generate_spec_content.py`). The expectation is that feature specs reference the OR abstraction they consume.
- **Hydra quality gate (live).** `lint-or-abstraction-anti-patterns.sh`, in the `conduction/hydra-gates` package, is wired into that package's runner as gate-23 (`or-abstraction-anti-patterns`) + into `run-quality.sh`. It flags the seven anti-pattern families (approval chains, audit-trail listeners, tenant middleware, RBAC services, workflow engines, direct PDOK calls, manifest entries lacking `optionalIntegrations` where applicable) backing the seven `consume-or-*-fleet-wide` umbrellas and `optional-integration-pattern`, plus — per ADR-051 §4 — the data-driven OR-owned-capability duplication rules keyed to this ADR's abstraction table. WARN-only for the first 90 days post-acceptance, then auto-BLOCK on the bake-in epoch.
- **This ADR list updates when OR adds an abstraction.** Keeping the list current is the OR team's responsibility; when a new abstraction becomes stable, it goes in this table via a small PR against this file.

## Consequences

### Positive

- **One source of truth per capability.** Features of files/notes/tasks/calendar/mail/contacts/etc. evolve in OR; every app benefits.
- **Cross-app consistency.** "Jan is the applicant on this case" means the same thing in procest, pipelinq, and zaakafhandelapp.
- **Smaller apps.** Each app ships less code because it consumes more. A new app in 2026 should be mostly schemas + app-specific business logic; the plumbing is OR.
- **Uniform audit/RBAC/retention.** Government compliance (Archiefwet, AVG, Woo, BIO) has one implementation to verify, not 13.
- **The integration registry compounds.** When OR adds the `integration-calendar` leaf, every app using OR objects gets meeting linkage without any per-app work.

### Negative

- **App authors need to learn OR's contracts.** The onboarding curve for a new Conduction developer includes understanding OR's schemas, RBAC model, audit trail, and integration registry. Mitigated by OR's docs + this ADR list.
- **OR becomes a bottleneck for shared changes.** If a capability needs a fix, OR has to ship it. Mitigated by keeping OR fast-moving + prioritising the long-tail abstractions that unblock multiple apps.
- **Exception discipline matters.** Without rigorous review of the app-local ADR justifications, exceptions become the norm. Mitigated by the code-review gate and the explicit sunset date on prototype exceptions.

### Migration

Apps currently in violation (Integriq's bespoke linked-entity handling, Decidiq's X-DECIDESK-* CalDAV properties, app-local audit copies) are not required to migrate immediately. Each gets a tracked "consume-OR-abstraction" issue with a target date. See the openregister integration registry umbrella ([openregister#1307](https://codeberg.org/Conduction/openregister/issues/1307)) for the calendar/email/deck/contacts/talk migration pattern.

## Related

- **ADR-019** — Integration Registry Pattern (the first concrete instance of this principle).
- **ADR-024** — App manifest (fleet-wide adoption). The shared `CnAppRoot` shell is itself an absorbed abstraction — every app consumes the shared shell rather than hand-rolling router / sidebar / dependency-check. The coordination spec `hydra/openspec/changes/adopt-app-manifest/` sequences the fleet migration and adds gate 22 (`manifest-validation`).
- **ADR-031** — Schema-declarative business logic over service classes (the schema-engine dual to this ADR — when the abstraction is a schema extension, it's consumed in the schema register, not in a service class).
- **ADR-048 / ADR-051** — semantic references (read) + semantic handoffs (write/convert), the two newest OR-owned capability rows above. ADR-051 §4 strengthens this ADR into the exclusivity rule documented in "Exclusivity — strengthened by ADR-051 §4".
- **Openregister spec** — `openregister/openspec/changes/pluggable-integration-registry/` (the implementation that made the integration class of abstractions consumable).
- **Stale-duplicate incident 2026-04-19** — app repos carried stale copies of `adr-004-frontend.md` that drifted from the hydra master; removed across all app repos. The lesson that seeded this ADR.

## Ownership

- The OR team owns the list of abstractions in this ADR.
- Each app's maintainers own applying it inside their repo.
- Hydra reviewers enforce it at code-review time.
