---
name: or-schemas-and-registers-are-public-lookups-objects-are-scoped
description: "Ruben's OpenRegister access rule (Feb 2026): schemas and registers are always readable for lookup with no multitenancy filter, while objects stay behind RBAC and multitenancy, and _extend must reuse the same object RBAC"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: prompts-2026-02.md
  visibility: public
---

Ruben ruled this while debugging Softwarecatalogus access (2026-02-21 to 2026-02-23):
- **Schemas and registers are lookups.** The frontend must be able to list and read them, so the organisation filter (multitenancy) does not apply to schema/register overviews. "We should filter by organisation when getting objects belonging to schemas and registers, not when getting overviews of schemas and registers themselves" (2026-02-21). If a schema must be public, give its own RBAC read right to the group `public` instead of switching RBAC off (2026-02-23).
- **Objects stay protected** by RBAC and multitenancy. Disabling RBAC for schema lookups must not leak into object reads (2026-02-22).
- **`_extend` is not a bypass.** Forward and reverse extends must apply the same RBAC as a normal object read, by reusing the existing RBAC code path rather than duplicating checks (2026-02-23). RBAC can depend on a property value (e.g. contactpersoon visibility by organisation type), so the check has to run on the fetched objects.
- File endpoints of publicly readable objects (logos) must serve the file to anonymous users, not a 404 or auth error (2026-02-20, 2026-02-22).

**Why:** turning RBAC off on lookups fixed the frontend but risked leaking objects; a separate check for extends would drift from the main one.
**How to apply:** when an endpoint is "too strict", ask first whether it is a lookup (schema/register metadata) or object data. Relax only the lookup, and verify object endpoints with a real non-admin user of a real organisation.

Related: [[organisations-profiles]] a private note
