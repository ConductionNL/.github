---
name: schema-research-strategy
description: Schema definitions should be researched from schema.org, standards, competitor models, and API docs — OpenRegister metadata must not be duplicated
metadata:
  type: project
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

Schema exploration is a research phase in the Specter pipeline, between feature gathering and spec creation.

**Why:** Feature buckets become real specs only when backed by concrete data model definitions. Without schemas, Hydra has to invent the data model from scratch.

**Sources for schema research:**
1. Schema.org — standard vocabularies (schema:Invoice, schema:Person, etc.)
2. ISO standards / NL standards — industry-specific field definitions (UBL, ISO 20022, StUF)
3. RFCs — protocol data structures (vCard, iCal)
4. Open-source competitors — parse DB migrations/ORM models/API schemas from GitHub repos
5. Closed-source competitor APIs — scrape OpenAPI/Swagger specs from docs
6. Dutch government standards — ZGW, Klantinteracties, DigiInkoop schemas

**OpenRegister metadata (DO NOT DUPLICATE in schemas):**
Every OpenRegister object already has: id, uuid, uri, version, createdAt, updatedAt, owner, organization, register, schema, relations, files, auditTrail, notes, tasks, tags. App schemas only define domain-specific properties.

**How to apply:**
- `generate_schemas.py` should reference schema.org types and use standard property names
- Competitor data models should be harvested during `specter-research-app` (new sub-phase)
- Schema definitions feed into the spec push pipeline as data model context
- Schemas are written to `docs/SCHEMAS.md` and `lib/Settings/{app}_register.json`
