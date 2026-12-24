---
name: publish-is-rbac-not-self-published
description: "Anonymous publication in OpenRegister/OpenCatalogi is RBAC (publicatiedatum<=$now + public group), NOT the deprecated @self.published predicate"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4c58acf6-f49c-4fae-a501-5e44512a96f5
  hub: or-gotchas
  visibility: public
---

**Publishing = RBAC, not `@self.published`.** `@self.published`/`@self.depublished` object-metadata is a DEPRECATED OpenRegister predicate — removed in OR's `deprecate-published-metadata` change (BREAKING, shipped): stripped from `MagicMapper` base columns, `SaveObject::setSelfMetadata()`, search/index/Solr; a migration drops the columns; `ImportServicePublishDeprecationTest` guards it stays gone. **Do not "fix" the so-called `@self.published` gap by re-adding `setPublished()` — that reverts the breaking change.**

**The live anon-publication model** is OpenRegister RBAC via the `$now` dynamic variable. A schema grants anonymous read by config (e.g. `opencatalogi/lib/Settings/publication_register.json`):
```json
"authorization": { "read": [
  { "group": "public", "match": { "publicatiedatum": { "$lte": "$now" } } },
  "authenticated"
] }
```
`MagicRbacHandler` resolves `$now` server-side, anon callers auto-qualify for the `public` group (`qualifiesForPublic`), and the date predicate becomes SQL. "Publishing" = `saveObject` with `publicatiedatum` set; depublish = set `depublicatiedatum`. No publish endpoint, no `published` column. opencatalogi's `publish-workflow` e2e asserts visibility "with no reference to a publish action or `@self.published`." So anon `/api/{catalogSlug}` + `/api/federation/publications` work TODAY via RBAC.

**Consequence — the fleet "@self.published gap" was a MISDIAGNOSIS** (corrected 2026-06-15). A 2026-06-11 federation-testbed note (true-then, about the deprecated predicate) got copied into blocker-notes; campaign agents then DEFERRED anon legs citing it (softwarecatalog open-data-publishing + federated-catalog-sync, decidesk publish-decisions-via-opencatalogi + citizen-participation). Those legs are BUILDABLE now via `publicatiedatum<=$now` — decidesk objects are register-owned (normal RBAC save path), so the magic-mapper limitation never applied. TO FIX: re-spec the stale blocker-notes; opencatalogi `woo-compliance` DIWOO `diwoo:atTime` reads `@self.published` (empty for magic-mapped) → latent bug, map to `publicatiedatum`; refactor opencatalogi read-paths still reading `@self.published` (`EventService::isObjectPublished/publishObject`, `PublicationQueryService::isObjectPublic`, `DcatService`) onto the RBAC field; retire OR `CODE-REVIEW-IMPROVEMENT-PLAN.md` BUG-OBJ-3. OPEN: confirm `@self.published` is fully removed from OR `development` vs residual (opencatalogi was inspected on a `consolidated` branch). See [[fleet-openspec-reconciliation-2026-06-14]] and [[opencatalogi-publishing-dcat-model]].
