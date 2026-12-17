---
name: no-intake-layer-a-form-submit-creates-its-destination-object
description: "Ruben, 10 Oct 2026 (decision 179, fleet-wide): no in-between intake objects; a form submit creates its destination object directly and validates against that object's schema, with an OpenRegister draft status instead"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

The inventory found intake objects never turned into anything: portaliq gave a reference before any case existed and a background job checked it later; pipelinq's enquiry and integriq's Open Formulieren submission followed the same pattern; dossiq's `portaalVerzoek` was written by bezwaar and klacht but never became a case.
- Specs: hydra #748 (ADR-117 plus the fleet change), one change each in openregister, dossiq, portaliq, pipelinq, buildiq, integriq, larpinq.
- Decision 180: OpenRegister gets a stored lifecycle status `draft`/`active`; a draft runs every validation except `required`; promotion runs full validation; drafts do not count as received (proposed labels "Voorlopig"/"Definitief").
- Decision 189: a buildiq form can be saved as a draft with findings shown; publishing needs zero findings.

**Why:** intake objects hide validation failures until a background job runs, after the resident already got a reference.
**How to apply:** never build anything new on an intake queue; new forms name their destination schema and validate against it at submit.

Related: [[procedures-are-configuration-code-is-generic]]
