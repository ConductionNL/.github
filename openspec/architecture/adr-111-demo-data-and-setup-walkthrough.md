# ADR-111: Every app ships demo data for every schema, offered first in a setup walkthrough

**Status**: proposed

**Date**: 2026-08-27

## Context

An app installed from the App Store opens on an empty list. Nothing renders,
because nothing exists. The person evaluating it — a municipal CISO, a VNG
architect, a developer sizing an integration — has to author objects by hand
before they can see whether the app does anything, and the schema they must
satisfy is exactly the thing they do not know yet.

That is the moment most evaluations end.

Measured 2026-08-27 across the fourteen fleet apps checked out locally:

| | |
|---|---|
| schemas declared | **598** |
| schemas with any demo data | **16** (all in OpenRegister) |
| apps declaring `setup.steps` | **10** |
| apps whose FIRST step offers demo data | **0** |

So 97% of the fleet's data model has nothing to show, and not one app opens by
asking the only question a new administrator actually has.

⚠️ **The first draft of this ADR said "1 app (launchpad)", and that was measured
with the wrong instrument** — a scan for `src/**/*Wizard*.vue`. The fleet's
walkthrough is not a Vue file an app writes; it is `setup.steps[]` in
`src/manifest.json`, rendered by a shared component. Ten apps have one, and
launchpad is not among them. Counting the artefact instead of the declaration
undercounted adoption by 10× and would have justified building a component that
already exists.

### What already exists — this ADR adds one rule to it, and nothing else

ADR-042 already defines the whole mechanism, and it is in use:

- **`CnSetupWizard`** in `@conduction/nextcloud-vue` renders a
  `manifest.setup.steps[]` array. Apps do not write a wizard; they declare steps.
- **`app-manifest-v2.schema.json`** types those steps —
  `info`, `config-fields`, `choice`, `run-action`, `summary`, `component`.
- **`POST /api/setup/action/{action}`** runs a step's privileged server-side
  action. The schema is explicit that "the wizard never writes OpenRegister
  objects from the browser".
- **OpenRegister** ships five `type: mock` descriptors and an admin-only,
  idempotent forced re-import at
  `POST /api/register-descriptors/{app}/{slug}/import`.

Every piece of the install path exists. What is missing is that all ten
declaring apps open with a `welcome` step, and none of them offers the demo data
that would let the reader see the app work.

## Decision

**Every app MUST ship demo data covering every schema it supplies, and MUST open
its setup walkthrough by offering to install it.**

### Rule 1 — Demo data covers every schema

Each register an app declares MUST have a matching `x-openregister.type: mock`
descriptor carrying **at least three objects for every schema in that register**.

Three, not one: one object cannot show a list as a list, cannot distinguish an
empty state from a populated one, and leaves a detail page with no sibling to
page to. Three is the smallest number at which the UI demonstrates itself.

### Rule 2 — Demo data is GENERATED from the schema, not written by hand

`hydra-gates/scripts/lib/generate_mock_register.py` — vendored into every app
by the `conduction/hydra-gates` composer package, and the same file gate-99 runs
— derives every value from the schema
that will validate it: `enum` picks from the enum, `pattern` is satisfied,
`format` drives the shape, `minimum` and `maxLength` are honoured, `required` is
always populated.

🔴 **This rule exists because hand-written demo data is wrong in a way nobody
sees until the demo.** A status outside its own enum, a required field quietly
omitted, a colour that fails `^#[0-9A-Fa-f]{6}$` — each looks fine in review and
fails at import. Generated data is conformant by construction and re-validated
by `--check`.

🔴 **ONE COPY, IN THE PACKAGE THE GATE RUNS FROM.** The generator briefly lived
here in `hydra/scripts/` as well, and within minutes the two copies had drifted:
a `basename(".")` fix landed in the gate's copy only, so the other wrote
`._mock_register.json` instead of `<app>_mock_register.json`. The producer and
the validator must be the same file — this repo ships a gate about exactly that
class of drift, and the design said so before the drift happened.

It is also the only way the rule is achievable at all: 562 uncovered schemas at
three objects each is ~1,686 objects across payroll, archival, procurement,
education and case management. Nobody has that vocabulary.

An app that wants curated, domain-true data for a headline schema keeps it —
`--keep` tops up only what is short.

### Rule 3 — Demo data NEVER installs itself

A mock register is imported on demand and never by a Repair step. Sample data
appearing on a production instance because somebody upgraded is a data-integrity
incident, not a convenience.

This is why `type: mock` descriptors are excluded from the register-descriptor
inventory's "absent" reporting: a mock that is not installed is not missing.

### Rule 4 — `setup.steps[0]` offers the demo data

Every app MUST declare `setup.steps` in `src/manifest.json` per ADR-042, and its
**first entry** MUST be the demo-data offer: `id: "demo-data"`.

It MUST be a question, not an action. Declining is a first-class answer and the
walkthrough MUST be completable without installing anything — an app that
installs sample data because somebody clicked Next has done the thing rule 3
forbids, one screen later.

Ten apps currently open with a `welcome` step. A welcome screen tells the reader
what the app is; the demo-data offer lets them see it. The second is worth more,
and there is no reason it cannot also say hello.

Later steps are the app's own business. Only the first is fleet-wide.

### Rule 5 — The step runs the existing action, not a new one

The demo-data step is a `run-action` (or a `choice` gating one) whose action
installs the app's mock descriptors through
`POST /api/register-descriptors/{appId}/{slug}/import` — already
administrator-only, idempotent, forced past the version gate, and reporting its
outcome.

Apps MUST NOT write a browser-side installer for this. ADR-042's schema already
requires it: *"the wizard never writes OpenRegister objects from the browser."*

### Rule 6 — A mock descriptor is attributed by the app id, never the directory

`x-openregister.app` MUST carry the `<id>` from `appinfo/info.xml`. It is the
field the descriptor inventory resolves a register to an app by, so a wrong
value names an app that does not exist — and a cross-app id is a runtime
lookup: it finds nobody rather than erroring.

This is not hypothetical. The generator took the checkout directory name, and
**five of eight apps measured already ship an `<id>` that differs from their
directory**: larpinq, learniq, humaniq, decidiq and buildiq. Every one of their
descriptors named a non-existent app, and the `occ openregister:descriptors:list
--app=…` hint printed inside the descriptor's own description resolved nothing.

The output file is named for the same id, so one app has exactly one mock
descriptor. Two would import the demo data twice.

### Rule 7 — An app seeds only the registers it declares

A descriptor sitting in an app's tree is not necessarily that app's register.
openregister ships `n8n_workflows.openregister.json`, which declares
`x-openregister.app: n8n` — the n8n app's register, carried along so it installs
together. Generating demo data for it put five foreign schemas into
openregister's own descriptor, under a register openregister does not own, and
openregister's `validate-register` rejected them for missing `slug` (a field
n8n's schemas do not declare). Two CI checks failed on it.

The inventory already attributes by the DECLARING app. The generator MUST apply
the same rule, or the two tools describe different fleets.

### Rule 8 — Coverage is measured from the declaration, not from a file's location

The tooling MUST resolve a register's schemas from every descriptor an app
ships, not only from files that also declare a register. Fleet descriptors are
modular: **humaniq declares its register with a list of 54 schema names in one
file and defines all 54 across thirty others that declare no register at all.**

Sweeping definitions only from register-declaring files left every one of those
names unresolvable, and the tool reported `declares no schemas — nothing to
generate` and exited 0. Three apps were written off as having no schemas on the
strength of that sentence; humaniq alone has 54 and now ships 162 demo objects.

The general rule this is an instance of: **the predicate that finds the files
must be at least as wide as the thing being collected.** A narrower one does not
error, it under-reports, and an exit code of 0 makes the under-report look like
an answer.

## Consequences

- (+) Every app demonstrates itself on first open, with data that satisfies its
  own schemas.
- (+) Demo data regenerates when a schema changes, so it cannot silently rot.
  A drifted schema surfaces as a `--check` failure rather than a half-loading demo.
- (+) One install path, already tested, instead of twenty-one.
- (−) Every app gains a generated descriptor. For the larger apps this is a big
  file — procest 435 objects, scholiq 354, pipelinq 321. They are generated and
  regenerable; review the generator, not the output.
- (−) ⚠️ **A CLAIM THIS ADR MADE AND HAS RETRACTED.** The first version said 55
  schemas across softwarecatalog and docudesk "are not valid JSON Schema" and
  that those apps must fix them before they can comply. That was wrong, and the
  error was in the checker, not in those apps.

  What the checker did not know was OpenRegister's dialect. `required: true` on
  a property is OpenAPI 2.0 rather than a JSON Schema array — and 38 of the 42
  properties carrying it are ALSO named in their parent's array, so it is
  redundant, not contradictory. `oneOf: []` and `minLength: null` are placeholders
  written by a form builder for keywords that do not apply, not constraints no
  value can satisfy. And `type: "file"` is a first-class OpenRegister property
  type — `PropertyValidatorHandler::$validTypes` lists it and handles it — which
  jsonschema, knowing only the seven JSON Schema types, called invalid.

  Corrected, both apps generate clean: softwarecatalog 36 findings → 0 across 38
  schemas, docudesk 70 → 0 across 75.

  🔴 The lesson is the DIRECTION of the error. A validator that calls conformant
  data invalid sends an author to "fix" schemas that were already right, and this
  document had that conclusion written into it as architecture. Before recording
  "their data is wrong", check whether the rule being applied is the one the
  platform actually enforces.

  What survives as a real finding is much smaller: FOUR properties are marked
  `required: true` and are NOT mirrored in their parent's `required` array, so
  they are required in the author's intent and enforced by nothing. Those are
  reported to their owners rather than promoted here, because making a field
  required changes what saves.

## Evidence

Generating into throwaway copies of fourteen apps, 2026-08-27:

```
first pass    598 schemas · 1,794 objects · 529 clean · 69 invalid
after fixes   every app measured generates and validates CLEAN
```

The 69 resolved into two populations, and BOTH were the generator's, not the
apps':

- 14 were plainly generator defects — `pattern` ignored, a character-class
  lookup table where a parser belonged, an open quantifier that ignored
  `minLength`, a recursion cap that dropped required properties.
- 55 were the CHECKER misreading OpenRegister's dialect. See the retraction in
  Consequences.

Nine apps now generate with zero findings: larpingapp 10 schemas, portaliq 13,
scholiq 118, pipelinq 100, launchpad 1, decidesk 39, openbuild 6, softwarecatalog
38, docudesk 75.

Every defect in that list was found by ROLLING OUT, not by review — five apps
surfaced five, the next three surfaced two more, and the last two surfaced the
dialect family. Breadth first is why the bar is now known to be reachable rather
than assumed to be.

## Enforcement

| Gate | Checks |
|---|---|
| `demo-data-coverage` | every schema in every declared register has ≥3 demo objects, and each satisfies its schema |
| `setup-demo-data-first` | the app declares `setup.steps` and `steps[0].id` is `demo-data` |

Rules 6–8 are enforced in the generator itself rather than as separate gates,
because each of them is a way the generator can produce a plausible, valid,
exit-0 result that is wrong — so the check belongs where the value is made. They
are covered by `test_generate_mock_register.py`, whose arms were each verified
by reverting the fix and confirming the suite goes red: without them it reports
5, 2, 2 and 1 failures respectively.

🔴 One of those arms initially stayed GREEN under revert, because it called the
helper directly and never ran `main()` — the fix changed only which expression
`main()` assigned. A test that cannot see the call site cannot see the defect.

Both are **diff-scoped**. A fleet of apps that predate this ADR must not have
every branch reddened for inherited debt — that is how a gate gets switched off,
and gate-98 shipped that exact regression the day before this ADR was written.

## Relationship to other ADRs

- **ADR-042** (setup wizard) — this ADR adds ONE rule to it: which step comes
  first. The component, the manifest contract, the step types and the privileged
  action endpoint are all ADR-042's and are used as they stand.
- **ADR-005** (register import via Repair steps) — unchanged. Real registers are
  still seeded by Repair steps; demo data explicitly is not, per Rule 3.
- **ADR-010** (NL Design System) — the walkthrough is a normal NC component and
  inherits the theming and WCAG 2.2 AA obligations already in force.
- **ADR-008** (testing) — the walkthrough's first step is user-facing behaviour
  and needs e2e coverage like any other.
