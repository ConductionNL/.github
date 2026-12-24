---
name: learniq-default-tenant-is-a-fixed-uuid
description: "Ruben's option A (2026-09-29): learniq's fallback tenant is the fixed uuid 00000000-0000-4000-8000-000000000000, not the Nextcloud instance id, with a per-user binding that wins"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Before 2026-09-29 the learner tenant fell back to the Nextcloud instance id, which broke cmi5 statements (`xapi-statement` requires a UUID) and put UI-created work groups in a different tenant from seeded data.

Ruben chose option A: `CallerTenantResolver::DEFAULT_TENANT = '00000000-0000-4000-8000-000000000000'`, used by all 8 call sites; a per-user binding still wins (`occ user:setting <uid> learniq tenant_id <uuid>`). Repair step `MoveInstanceIdTenantToDefaultTenant` rewrites old rows. Docs: learniq `docs/Technical/tenants.md`. `KeyAdminController` deliberately keeps its own read (no binding = super-admin). PRs #1500, #1511.

**Why:** one predictable tenant for seed and UI data, valid as a UUID everywhere.
**How to apply:** never derive a tenant from the instance id; resolve through `CallerTenantResolver`.
