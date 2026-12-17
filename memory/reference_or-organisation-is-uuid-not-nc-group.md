---
name: or-organisation-is-uuid-not-nc-group
description: "OpenRegister multi-tenancy _organisation is an OR Organisation UUID, NOT an NC group id"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4bab192c-7322-425b-9b06-72d2f35d21ae
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

OpenRegister multi-tenancy is its **own `Organisation` entity** (table
`oc_openregister_organisations`: uuid, name, owner, users[], groups[]), NOT Nextcloud
groups. Every object's `_organisation` column holds the **OR Organisation UUID** (e.g.
`286a9152…` = "Default Organisation"), set on save from the user's active OR org via
`OrganisationService::getActiveOrganisation()` / `getOrganisationForNewEntity()`.

**Gotcha (hit in hermiq kill-switch):** any tenant-scoped feature MUST key on the OR org
UUID that objects carry, NOT an NC group id. Assuming `organisation == NC group id`
(a plausible-sounding ADR-001 shorthand) silently breaks: a group-keyed control never
matches an object's `_organisation`, so it appears to work but affects nothing.

Key APIs (inject OR classes directly; hermiq already depends on OR `ObjectService`):
- `OCA\OpenRegister\Db\OrganisationMapper`: `findByUuid`, `findAll(limit,offset)`,
  `findByUserId(uid)`, `findByName`. `Organisation`: `getUuid/getName/getOwner/getUserIds`.
- `OrganisationService`: `getUserOrganisations()`, `getActiveOrganisation()`,
  `hasAccessToOrganisation(uuid)` (true for admin or member).
- **Pin an object to a specific org** by passing `@self.organisation => <uuid>` in the
  saveObject payload — OR's `SaveObject` honours it ONLY for an instance admin or a
  verified member of that org (SB1 cross-tenant-injection guard); otherwise it stamps the
  caller's active org. Without pinning, an admin writing for another tenant lands the row
  in their OWN org and read-back-by-org fails → duplicate on every write.
- Org "admin" bar with no clean OR role model: use instance-admin (`IGroupManager::isAdmin`)
  OR `Organisation.owner === uid`. "Default Organisation" has an EMPTY owner → only
  instance admins manage it.

See [[hermiq-nextcloud-hermes-port]] human-approval-gate kill-switch.
Related object save gotchas: [[or-object-roundtrip-save-gotchas]].

Oct 2026: a dossiq "tenant" is an OpenRegister Organisation (dossiq retired its own tenant store on 10 Oct, commit 6c30f44d2), and organisations are not register/schema objects, so CnIndexPage and CnDetailPage could not load them from manifest config. nextcloud-vue #1743 adds `entitySource: "organisations"` (index: rows from GET /apps/openregister/api/organisations, no paging, no add/copy/delete; detail: record from /organisations/{id}, `@objectId` is the uuid, a 403 or 404 shows not-found, no Edit button). Satellites keep `tenantRef` = organisation uuid, so tabs use an object-list with `filter: {"tenantRef":"@objectId"}`. openregister #4676: `GET /api/organisations/{uuid}` now measures usage after the access check: users and groups counts, storage bytes from the file cache, requests from the TenantQuotaMiddleware counter (only with a request quota and APCu), bandwidth always null; lists return null for storage, bandwidth and requests instead of 0.
