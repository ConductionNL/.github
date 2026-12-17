---
name: tender-spec-decisions
description: Decisions made about which tender-derived specs to build, what's already covered, and what's out of scope
metadata:
  type: project
  node_type: memory
  hub: hub_business
  visibility: public
---

Decisions from tender analysis review (2026-03-15):

## Already Covered
- **Migration tooling**: OpenRegister already imports CSV, JSON, and Excel — this IS the migration path
- **Koppelingen**: All integrations (BRP, BAG, KVK, StUF, etc.) go through OpenConnector
- **BRP/KVK/BAG testing**: Can set up local registers in OpenRegister for testing without live connections

## Out of Scope
- **DigiD/eHerkenning**: We don't supply a MijnOmgeving/burger-portaal

## Needs Research
- **Legesberekening**: Interesting, needs deeper research on what municipalities actually want
- **B&W Besluitvorming**: Need to determine if there's a standardized workflow or if it's mainly iBabs/Notubiz integration vs n8n/windmill workflow

**Why:** Focus spec work on functional gaps that add competitive value, not on things already solved or out of scope.

**How to apply:** When creating OpenSpecs, check this list. Don't create specs for items marked "Already Covered" or "Out of Scope".
