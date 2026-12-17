---
name: schemaorg-marker-convention
description: "Which schema.org marker OpenRegister's resolver actually reads (x-schema-org), and the fleet-wide adoption state + cheap-win pass"
metadata:
  node_type: memory
  type: reference
  originSessionId: d4c91b29-4ed2-4b91-9e8a-7d8f248c43e1
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

Fleet-wide schema.org linkage audit (2026-07-05, all 20 apps-extra apps).

**The one resolver-wired marker is schema-level `x-schema-org`.** OpenRegister's `JsonLdContextService::getImplementedTypes()` (verified in code) reads `implements[]`, `jsonld.type`, and schema-level **`x-schema-org`** (`"x-schema-org": "schema:X"`, sibling of title/properties). It EXPANDS only `schema:`-prefixed CURIEs or absolute IRIs (`expandSchemaOrgMarker()`) — a bare name (`"Invoice"`) or a non-schema prefix (`"schatkist:BankingRule"`) is silently dropped.

**Decorative / dead markers (NOT read by the resolver):** `@type` (pipelinq used 25+ — also actively read ELSEWHERE by SchemaImport DialectDetector for inbound JSON-LD detection, so don't leave a stray `@type` schema.org CURIE in a schema DEFINITION), `x-schema-org-type` (procest), and the non-canonical `x-openregister.schemaType`/`schemaOrgType` (launchpad/hermiq/scholiq). `implements[]` (ADR-048 cross-app resolution) is used by ~0 apps; property-level schema.org mapping = 0 fleet-wide. So the user's "is x-schema-org double with implements?" → NO; the real problem is under-adoption + convention drift, not redundancy.

**Answering "check all our apps":** only shillinq (99%) + hrmq use the wired key. Cheap-win pass PRs opened (all unmerged, 2026-07-05): scholiq#34 (drop invalid schema:EnrollmentRequest — 404s), shillinq#362 (drop invalid schatkist:BankingRule), pipelinq#340 (54 `@type`→`x-schema-org` renames + 12 dead-`@type` deletions that PRESERVE the live marker) + pipelinq issue#339 (deferred: 29 bare-name `@type` + 6 value-conflicts like client=Organization-vs-Person), planix#16, petstore#16 (base=main, no development branch), decidesk#110, openregister#274 (bag→PostalAddress/Place, brp→Person, kvk→Organization). procest already shipped the rename (PR#156/#157). Reports: scratchpad `schemaorg-findings.md` + `schemaorg-cheapwin-plan.md` (plan was partly STALE — it read local checkouts behind Codeberg dev; verify against origin/development before acting).

**Gotchas hit:** Codeberg rate-limits 2 same-title PRs/hr per user → give each app's PR a unique title. Some apps' default branch is `main` not `development` (petstore).

Remaining tranche (not started): additive `x-schema-org` on larpingapp (larping_event→Event), launchpad (Dashboard→WebPage), openbuild (Application→SoftwareApplication), opencatalogi (catalog→DataCatalog/publication→CreativeWork/organization→GovernmentOrganization), softwarecatalog (org/service/SoftwareApplication), portaliq/docudesk/doriath/hermiq/hrmq. [[adr045-mdm-surface-to-openregister]] [[cross-app-semantic-references-adr048]]
