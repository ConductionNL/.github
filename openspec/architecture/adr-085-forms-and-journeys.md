# ADR-085: Forms and Journeys Are OpenRegister Data, Rendered by One Runtime in Three Hosts

## Status
Proposed

## Date
2026-08-15 (Portaliq phase two)

## Context

`tilburg-woo-ui` implements citizen- and supplier-facing intake as hand-written
React. Measured 2026-08-15:

| Wizard | Route | Lines |
| --- | --- | --- |
| `ac-forms-applicatie` | `/forms/applicatie` | 2,434 |
| `ac-forms-koppeling` | `/forms/koppeling` | 2,334 |
| `ac-forms-product` | `/forms/product` | 2,328 |
| `con-forms-dienst` | `/forms/dienst` | 1,502 |
| `ac-register` | `/register`, `/aanmelden` | 1,366 |
| `con-forms-suite` | `/forms/suite` | 942 |
| `con-forms-index` | `/forms` | 68 |
| shared stepper + wizard-utils | — | 2,412 |
| **Total** | | **~13,640** |

Every one of them re-implements the same machine. `ac-register` is
representative: a `useState(0)` step index, a `renderStep(step)` switch, a
`getDisabledStatus(currentStep)` chain of per-index validation, a
`getStatus`/`getStatusMultiStep` pair driving the progress indicator, and a
`fetch()` that assembles a `FormData` body by hand — including a
`JSON.stringify`'d nested `contactpersonen` array and a logo file upload —
and POSTs it anonymously to
`/openregister/api/objects/voorzieningen/organisatie`.

The shared `con-stepper` extracted part of this: `defineStep(flavor, label)`,
`generateSteps()` with two-level `substeps`, per-step `condition` predicates,
and navigable/non-navigable groups. It is a good model. It is also **JavaScript
in one app's bundle** — invisible to every other app, and unchangeable by
anyone who is not editing that repository.

### What already exists, and what is actually missing

nc-vue's manifest v2 (2.22.0) is further along than the duplication suggests:

- `pages[].type: "form"` with `config.fields[]`
- `config.steps[]` — ordered `{ id, title, description?, fields[] }` groups
  (`manifest-form-logic`, REQ-MFL-1), authored by OpenBuild's
  `FormStepsManager.vue`
- `$defs.fieldValidation` — a closed `{required, min, max, pattern, message}`
  shape with documented per-type semantics
- `$defs.visibleWhen` — a shared, fail-safe visibility predicate with local /
  endpoint / OR-source modes
- `CnFormPage` renders all of it; `CnFormDialog` and `CnFormBuilder` exist

So **a single-form, multi-step wizard is already a solved, declarative
problem.** What Tilburg does that the manifest cannot express is the part that
spans forms:

1. **More than one object.** `/register` produces an organisation *and* a
   contact person. Others produce a product plus its usage relations.
2. **Branching between forms.** `con-form-applicatie-type-select-stage` picks a
   type, and the type decides which subsequent form is shown.
3. **Lookup-and-prefill.** `search-utils.js` (685 lines) and
   `organization-utils.js` resolve an existing organisation and pre-fill later
   steps from it, rather than asking again.
4. **A review step.** "Controleren" renders everything captured so far, from
   several forms, before submit.
5. **Resumability.** None of the seven wizards has it. Closing the tab loses
   everything. This is the most-reported defect on the surface and cannot be
   fixed once per wizard.
6. **Anonymous submission** with file upload and nested arrays.

Nothing in that list is Tilburg-specific. All of it is what a Dutch government
intake process looks like.

### The naming collision

OpenRegister already owns `flow`: the automation engine (ADR-065), with
`FlowController`, `FlowRunController`, flow runs, schedules, a visual canvas
and ~40 change specs. It is a server-side, event-triggered orchestration
engine. It is **not** a user-facing wizard, and overloading the word would make
every future sentence about either ambiguous.

`journey` is used in ADR-030 (Journeydoc) for a *documentation* capture
pattern. That is a different domain and the two never appear in the same
artifact, but this ADR states the distinction explicitly so a reader is never
left guessing which one a bare "journey" means.

## Decision

**A `form` and a `journey` are OpenRegister objects. One renderer renders them.
Three hosts mount that renderer.**

### 1. Two schemas in OpenRegister, in a `forms` register

- **`form`** — one submittable form. Its body is a manifest-v2
  `pages[].config` of `type: "form"`: `fields[]`, `steps[]`, `fieldWidgets[]`,
  and a target `register` / `schema`. **No new field grammar is invented.** A
  `form` object's `config` MUST validate against the same `$defs` the manifest
  already uses, so a form authored in OpenBuild, stored in OR, and rendered in
  the portal is one shape end to end.
- **`journey`** — an ordered, branching sequence over forms. It declares
  `steps[]` where each step is one of `form` (a `$ref` to a `form` object),
  `review`, or `confirmation`; a `next` rule per step (`visibleWhen`-grammar
  predicates over answers collected so far — **the existing predicate, not a
  second one**); the objects it produces (`writes[]`, each a
  `register`/`schema`/`mapping` triple); and its `access`
  (`anonymous | authenticated | minTrust`).

Both are ordinary OR objects, so they inherit RBAC, audit trail, versioning,
multi-tenancy and the object API for free (ADR-022, ADR-070). Neither app
stores them itself.

### 2. Journey state is an object, not a session

A started journey creates a **`journeyRun`** object holding the answers so far,
the current step, and the ids of anything already written. That is what makes a
journey resumable — by a magic link for an anonymous filer, by account for an
authenticated one — and it is what makes "save and continue later" a property
of the platform rather than a feature request per wizard.

A `journeyRun` holds citizen-submitted personal data before it becomes a real
record. It is subject to a declared retention period and is purged by a
background job. An abandoned run is not kept indefinitely.

### 3. Nothing is written until a step says so

A `journey` writes objects only at steps that declare `writes[]`. Answers live
in the `journeyRun` until then. A half-finished registration MUST NOT leave a
half-built organisation in the register — the failure mode the current
per-wizard `fetch()`-at-the-end approach avoids by accident and which a naive
step-wise implementation would introduce.

### 4. One renderer, in nc-vue

`CnJourney` renders a journey: progress indicator, step navigation, per-step
validation, review, submit, resume. It composes `CnFormPage` for each form
step; it does not re-implement field rendering. Two-level steps (a group with
substeps) and non-navigable groups are carried over from `con-stepper`, which
had them right.

### 5. Three hosts, one renderer

| Host | Mount | Use |
| --- | --- | --- |
| **Portaliq** | in page | Public intake — the citizen/supplier surface. Anonymous or bearer-session. |
| **nc-vue** | modal (`CnJourneyDialog`) | In-app capture from a list or detail view, without leaving the page. |
| **OpenBuild** | in page + designer | Authoring, plus rendering inside a built app. |

The hosts differ in *mount and chrome only*. A journey MUST render identically
in all three; a host MUST NOT add a step type, a field type, or a validation
rule of its own.

### 6. Authoring lives in OpenBuild, not in a new tool

OpenBuild's Page Designer already authors form pages and `FormStepsManager`
already authors `config.steps[]`. A **Journey Designer** is added there.
Portaliq and nc-vue render journeys; they do not author them.

### 7. Migration is proof-driven, not big-bang

Each Tilburg wizard is reproduced as a `journey` and verified against the React
original as a **control pair** — same inputs, same objects written, same wire
payload — before the React route is removed. `/register` goes first because it
is the smallest and the only anonymous one.

## Consequences

- ~13,640 lines of per-wizard React become data. A new intake process is
  authored, not compiled.
- Resumability, audit trail, retention, RBAC and multi-tenancy arrive for every
  journey at once, because they are OR object properties.
- A form is portable: the same `form` object renders in a public portal page, a
  Nextcloud modal, and a built OpenBuild app.
- **New risk: a mis-authored journey can now write objects.** Authoring becomes
  a privileged action needing its own authorisation, and `writes[]` mappings
  need validation against the target schema at author time, not at submit time.
- **New risk: `journeyRun` is a personal-data store outside the register's
  normal lifecycle.** Retention and purge are part of this decision, not a
  follow-up.
- nc-vue grows a substantial component. `CnJourney` must be route-split — a
  detail page must not pay for the journey renderer.
- The word "flow" keeps meaning exactly one thing (ADR-065). A journey MAY
  trigger a flow on submit; a flow never renders UI.

## Enforcement

- A `form` object's `config` is validated against the canonical manifest-v2
  `$defs` on write — the same validator, not a copy.
- A `journey`'s `next` predicates are validated against `$defs.visibleWhen`; a
  second condition grammar is a review-blocking finding.
- A gate rejects a host-local step type, field type or validation rule outside
  nc-vue.
- Every migrated wizard ships its control-pair evidence (objects written +
  wire payload diff) in the change that removes its React route. **A wizard is
  not migrated because the new one renders; it is migrated because the old one
  was measured beside it.**

## Related

- ADR-084 — the runtime that renders these in the public portal
- ADR-065 — the flow engine, which this ADR deliberately does not extend
- ADR-030 — Journeydoc: "journey" in the documentation sense, unrelated
- ADR-024 / `manifest-v2`, `manifest-form-logic` — the field and step grammar reused here
- ADR-022 / ADR-070 — apps consume OR abstractions; OR-backed persistence by default
- ADR-011 — schema property standards
- ADR-005 — fail-closed security (anonymous submission, `writes[]` authorisation)
