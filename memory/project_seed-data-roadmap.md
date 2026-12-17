---
name: seed-data-roadmap
description: ADR-016 mandates seed data in all apps; setup wizards are a future roadmap item; OpenRegister change seed-related-items extends ImportHandler for files/notes/tasks/contacts
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Seed data is mandatory for all Conduction apps per ADR-016.

**Current state (2026-03-23):**
- ADR-016 accepted, design.md template updated, apply/ff/continue commands updated
- OpenRegister change `seed-related-items` created (proposal stage) to extend ImportHandler for seeding files, notes, tasks, contacts linked to objects
- Existing apps (Pipelinq, Procest, Docudesk, Softwarecatalog, LarpingApp, ZaakAfhandelApp) still need seed data added to their `_register.json` files

**Future (Conduction roadmap):**
- Setup wizards: apps offer "Start with example data" vs "Start empty" on first install. Not immediate — current behavior is always-load.

**Why:** Empty apps cannot be meaningfully tested. Seed data enables automated browser testing, QA, and demos without manual data creation.

**How to apply:** When implementing any new feature that touches OpenRegister schemas, ensure design.md includes a Seed Data section and apply generates `_registers.json` entries.
