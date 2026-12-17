# ADR-047: OpenRegister Owns the AVG/DSAR Case-Management Workflow

## Status
Proposed

## Date
2026-07-03 (proposed)

## Context

ADR-022 established that apps consume OpenRegister abstractions rather than
reinvent them. ADR-045 extended that from the MDM *math* to the MDM *surface*,
and — in its Decision point 4 — named "a statutory GDPR/AVG right-of-deletion
workflow with app-specific notification templates" as the canonical example of
domain policy that **MAY stay app-side** under the ADR-022 exception.

Investigation on 2026-07-03 shows that carve-out is broader than the reality
warrants, on two counts:

1. **OR's DSAR capability is not a primitive — it is already a live surface.**
   OR ships `Service/Gdpr/DataSubjectRequestService` (generic, RBAC + tenant
   scoped: art-15/16/17/18/20/21), `DataSubjectDeadline` (art-12(3) maths),
   `DsarController` (NL-worded: `inzage`/`portabiliteit`/`vergetelheid`/
   `rectificatie`/`compliance`), `VerwerkingsactiviteitenController` (art-30
   register), a hash-chained audit trail, and a **839-line `src/views/avg/
   AvgIndex.vue`** wired into OR's manifest.

2. **pipelinq already consumes it.** `lib/Service/Avg/OrGdprBridge` (from the
   archived `2026-06-23-pipelinq-avg-adopt-or-gdpr` change) delegates discovery,
   deadline, export and legal-hold-aware erasure to OR. The "pipelinq cannot
   cleanly consume OR yet" note in pipelinq's `menu-layout.json` is stale.

What remains in pipelinq is a **parallel case-management workflow** — a
persisted `avgVerzoek` entity with a 9-state lifecycle (`lib/Service/Avg/*`,
~8 controllers, ~10 services, 6 jobs, 3 views: intake → deadline-tracking →
evidence → redaction → bundle → denial → archive/retention), plus NL-specific
policy (Dutch denial grounds, BSN/BRP/RvIG, AP-complaint escalation, 4-eyes
Dutch letters, Boekhoudplicht retention). A gap analysis found this is
**~70% already delegated to OR** and **~30% pipelinq-unique**, where the unique
30% splits cleanly into a *generic case-workflow spine* and *NL jurisdiction
policy*.

The crux is a data-model mismatch: **OR models DSAR as stateless on-demand
fulfilment (no persisted request/case); pipelinq models AVG as a stateful
tracked case.** That gap — not "OR can't do GDPR" — is the real seam. It is the
same drift ADR-022/045 exist to prevent: every app that fields data-subject
requests (procest, zaakafhandelapp, opencatalogi) would otherwise grow its own
case workflow.

## Decision

### OpenRegister owns the generic AVG/DSAR case-management workflow

The DSAR *case workflow* is a **register/schema-scoped OR capability**, not a
per-app rebuild. OR gains a persisted, stateful data-subject-request subsystem
on top of its existing stateless engine:

| Surface | What OR provides, generically |
|---|---|
| **Request/case entity + lifecycle** | A persisted `dataSubjectRequest` object with a configurable N-state status graph, handler assignment, `kenmerk`, receivedAt/dueAt/closedAt, retention stamps. |
| **Deadline tracking + escalation** | Not just art-12 maths (already present) but *tracking*: advance reminder, escalation, breach detection, idempotent deadline-event audit. |
| **Evidence collection** | Async multi-source harvest via **pluggable source providers** (OpenConnector et al.), dedup, collection-status tracking. |
| **Denial workflow** | Draft → finalise with a **config-driven grounds enum** and a mandatory regulator-reference gate. |
| **Redaction audit** | Field-level pre-bundle redaction with before/after + ground, distinct from erase-time pseudonymise. |
| **Signed export bundle** | Assemble (already present) + sign + one-time secure download + regulator dossier. |
| **Retention policy** | Windowed dossier hard-delete + evidence-PII scrub, **windows as config**, reusing legal-hold awareness. |
| **DPIA flag** | Manual/auto complexity flag on the case. |
| **Case-level access control** | Handler-scopes-own + officer override, layered on OR's object RBAC. |

### Jurisdiction is data, not code

The NL-specific overlay does **not** move into OR core. It is expressed as:

1. A **policy pack** — a config object (per jurisdiction/tenant) supplying:
   deadline durations, denial-grounds enum + wording, retention windows, intake
   channels, DPO/FG role mapping, letter templates.
2. Two **pluggable integration seams** OR defines and a leaf app binds:
   *identity verification* (NL → BSN/BRP/RvIG) and *regulator escalation*
   (NL → AP-complaint dossier).

OR stays generic; jurisdiction lives in data + bindings. This keeps ADR-045's
spirit ("jurisdiction policy is a thin overlay") while rejecting its conclusion
that the *whole workflow* is jurisdictional — the case spine is not.

### What a leaf app declares (and nothing more)

A leaf app that fields data-subject requests ships **no AVG UI, workflow, or
engine code**. It declares: the schema(s) in scope, a jurisdiction **policy
pack** (config), and **bindings** for the two integration seams. It links to
OR's AVG surface via the deep-link registry (ADR-019).

### Supersedes

This ADR **supersedes ADR-045 Decision point 4** for the data-subject-request
case workflow: the citizen `avgVerzoek` workflow (ADR-045's "System B") moves
into OR rather than staying app-side under the ADR-022 exception. ADR-045's
"System A" (MDM-tied deletion) continues to move with the MDM survivorship
change. The ADR-022 app-side exception remains available only for policy that
has *no* generic form and cannot be expressed as a policy-pack value or an
integration binding — a bar the case spine does not meet.

### Anti-patterns (review-blocking, once the OR surface ships)

- **App-local DSAR/AVG case workflow.** Any app persisting its own
  data-subject-request/`*Verzoek*` entity + lifecycle over OR objects.
- **App-local deadline-tracking / evidence / denial / redaction / bundle /
  retention engine** for data-subject requests.
- **Hardcoded jurisdiction in OR core.** Dutch (or any) statutory wording,
  grounds, or identity scheme baked into OR instead of the policy pack /
  integration seam.

Detected by the ADR-022 anti-pattern gate family (gate-23) once OR ships.

## Consequences

### Positive
- **One AVG/DSAR surface for the fleet.** Any register gets a compliant,
  tracked data-subject-request workflow without per-app work.
- **Smaller leaf apps.** pipelinq drops ~8 controllers, ~10 services, 6 jobs,
  3 views — replaced by a policy pack + two bindings + a deep-link.
- **Jurisdiction stays pluggable.** NL specifics are data; a second jurisdiction
  is a new policy pack, not a fork.

### Negative
- **OR takes on a stateful case subsystem**, not just stateless fulfilment — a
  new persisted entity, lifecycle, jobs, and a bigger UI to own and test. This
  is a genuine expansion of OR's remit and the main risk.
- **Generalising NL-hardcoded logic is the bulk of the work** (grounds, BSN/BRP,
  AP, retention windows → config + seams).
- **OR becomes the bottleneck for AVG changes** (standard ADR-022 trade-off),
  mitigated by an expressive policy-pack contract.

### Migration
pipelinq is the **pilot and reference**. Delivery is sequenced as OR changes
followed by a pipelinq retirement change:

1. **`dsar-case-subsystem`** (OpenRegister) — persisted `dataSubjectRequest`
   entity + lifecycle + deadline-tracking + evidence + denial + redaction +
   bundle + retention, all policy-parameterised. Built on the existing engine.
2. **`dsar-policy-pack-and-seams`** (OpenRegister) — the policy-pack config
   contract + the two integration seams (identity-verify, regulator-escalate);
   extend `AvgIndex.vue` to full case-management.
3. **`avg-consume-or-workflow`** (pipelinq) — ship the NL policy pack + BSN/BRP
   + AP bindings; move the `AvgRequests` entry **out of the navigation** by
   declaring it `section: "integrations"` (ADR-110), so it renders in the
   per-user settings modal's Integrations section rather than as a nav item;
   **retire** the app-local AVG surface. Gated on 1+2 landing.

   > **Amended 2026-08-26 by [ADR-110](adr-110-app-navigation-contract.md).**
   > This step originally read "replace the `AvgRequests` nav entry with a
   > deep-link into OR". That kept a navigation entry for a capability that had
   > left the app — it can never be the active route, carries no counter, and
   > reads as pipelinq's feature rather than OpenRegister's. ADR-110 gives such
   > links a destination outside the navigation. The entry is still relocated
   > rather than dropped, so ADR-044 Decision 5 still holds. Gate the entry on
   > `visibleIf: { appInstalled: "openregister" }`.

Until Phase 3 lands, pipelinq's AVG surface stays exactly as-is (the
`AvgRequests` menu entry is not removed). No other app migrates until the OR
surface is stable; each gets a tracked "consume-OR-avg-workflow" issue.

## Related
- **ADR-022** — Apps consume OpenRegister abstractions (this ADR extends it to
  the DSAR case workflow).
- **ADR-045** — OpenRegister owns the MDM surface (this ADR supersedes its
  Decision point 4 for the DSAR case workflow; System A still moves with MDM).
- **ADR-031** — Schema-declarative business logic (policy pack + grounds/windows
  as config, not app services).
- **ADR-019** — Integration / deep-link registry (identity + regulator seams;
  leaf links to OR's AVG surface).
- **ADR-110** — App navigation contract; **amends** this ADR's migration step 3:
  the leaf's link to OR's AVG surface is an `integrations` entry, not a nav
  deep-link.
- **`pipelinq/openspec/changes/archive/2026-06-23-pipelinq-avg-adopt-or-gdpr/`**
  — the earlier, partial move (engine adoption via `OrGdprBridge`) this ADR
  completes.

## Ownership
- The OR team owns the DSAR case subsystem + the policy-pack and integration-seam
  contracts, and keeps the ADR-022 abstraction table current as they stabilise.
- Each app's maintainers own migrating off their app-local AVG code onto a policy
  pack + bindings.
- Hydra reviewers enforce the anti-patterns at code-review time.
