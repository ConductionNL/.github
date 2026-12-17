---
name: openregister-audit-trail-mapper-drops-unknown-filters
description: "OpenRegister AuditTrailMapper silently drops filters it does not know (tenant_id) and the audit trail has no tenant column, so a per-tenant audit export held every tenant's entries"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq audit-pack export, 2026-09-29: passing a `tenant_id` filter to `AuditTrailMapper::findAll($limit, $offset, $filters)` did nothing, so on a multi-tenant install a pack held every tenant's entries.

Fix (learniq #1514, spec #1515): filter on the period only; attribute each entry through its object's `tenant_id` (`CallerTenantResolver`, read with RBAC/multitenancy off); exclude unattributable entries and count them as `unattributed_entries_excluded`.

**How to apply:** test doubles of the mapper must drop unknown filters the same way, or the test proves nothing.

Related: [[a-bare-control-param-is-a-property-filter]]
