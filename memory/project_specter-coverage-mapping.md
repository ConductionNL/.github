---
name: specter-coverage-mapping
description: How competitor features are mapped to a Conduction app + delivery layer (app/nextcloud/openregister) so that we can express which features we already cover via Nextcloud or platform vs. need to build
originSessionId: 4e984ce7-ac52-4b3a-a866-4b4ba215bdb3
metadata:
  type: project
  node_type: memory
  hub: hub_business
  visibility: public
---
`competitor_features` was extended with three columns on 2026-04-30:

- `app_slug TEXT` — which Conduction app this competitor capability is primarily mapped to (mydash / openregister / openconnector / opencatalogi / docudesk / ...). NULL = unassigned.
- `provided_by TEXT` — delivery layer. Values used: `app` (Conduction builds it), `nextcloud` (delivered by stock Nextcloud), `openregister` (delivered as platform service), `nextcloud-vue` (shared lib), or NULL.
- `resolved_by TEXT` — specific component reference, e.g. `nc:calendar`, `nc:mail`, `nc:contacts`, `nc:xwiki`, `nc:files`, `nc:appstore`, `nc:auth`, `nc:user_ldap`, `nc:mobile`. Optional.

This mirrors the existing columns on `canonical_features` (`provided_by`, `resolved_by`, `resolution_layer`) so the same vocabulary applies pre- and post-canonicalisation.

`scripts/build_canonical_features.py` was patched to use per-feature `app_slug` with a fallback to `competitor_apps`:
```sql
WHERE cf.app_slug = %s
   OR (cf.app_slug IS NULL AND ca.app_slug = %s)
```
And `mydash` was added to the hardcoded loop.

**Why:** Competitor features often correspond to capabilities Conduction already has via Nextcloud (Calendar widget = `nc:calendar`), via a platform service (Audit logging = openregister), or via existing apps (Knowledge base = `nc:xwiki`). Without this layer, every competitor feature looked like a green-field build on Conduction's side. The `provided_by`/`resolved_by` distinction lets gap reports separate "we don't have this" from "we already have this via X".

**How to apply:**
- When importing new competitor research, set `app_slug` + `provided_by` per feature, not just `competitor_apps` at the competitor level.
- "Integration: X" rows from competitors that are really tile widgets → `app_slug='mydash'` + `provided_by='app'`. Only the connector framework (Integration Builder etc.) maps to openconnector.
- Stock Nextcloud apps → `provided_by='nextcloud'` with a `resolved_by='nc:<app_id>'` reference matching `nextcloud_marketplace.app_id`.
- AI features → split: UX surface = `mydash` + `provided_by='openregister'`; AI infrastructure (LLM choice, governance, audit) = `openregister` + `provided_by='app'`.
- SSO / RBAC / Conditional Access / provisioning → `openregister` + `provided_by='nextcloud'` (Nextcloud's auth stack delivers it; OpenRegister governs/audits).
