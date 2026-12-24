---
name: or-register-import-union-merge
description: "OpenRegister register import unions duplicate schema definitions across config files, corrupting required/properties"
metadata:
  node_type: memory
  type: reference
  originSessionId: a213238a-e723-4325-ade6-9f5c5c737264
  hub: or-gotchas
  visibility: public
---

OpenRegister's register import **deep-merges / UNIONS** every definition of a schema slug it finds across a register's config set (the monolithic `lib/Settings/{app}_register.json` PLUS every `lib/Settings/register.d/*.json`). It does NOT replace on version bump. So when a schema evolves in a register.d file but the OLD definition is left in the monolith, the live schema ends up with the **union**: `required` arrays get concatenated (with dupes) and conflicting property constraints get merged.

Observed 2026-07-02 on **shillinq** (Codeberg issue **#359**): `AnalyticalDimension` (ADR-037 unify-dimensions) was defined in `register.d/bookkeeping-cost-centers-dimensions.json` (canonical) AND still in `shillinq_register.json` (stale, duplicated as TWO JSON keys ~lines 19115 + 23030). Live schema (OR schema id 1178) = union → `dataType` wrongly `required` + stale `code.pattern ^[a-z][a-z0-9-]*$`. This broke `InitializeSettings` CostCenter/project seeds ("required property (dataType) is missing") and later rejected uppercase codes (CC-001). Blast radius: 64 slugs defined in >1 file, **48 with conflicting required arrays**, 53 live schemas with duplicate required entries.

**Fix pattern (per-schema surgical):** (1) remove the stale constraints from the monolith def (both dup blocks) — for AnalyticalDimension: dropped `dataType` from `required` and removed `code.pattern`; (2) repair the live schema row directly — `UPDATE oc_openregister_schemas SET properties=$$..$$, required=$$..$$ WHERE id=<id>` set to the canonical register.d shape (dollar-quote the JSON). **Both are needed:** the direct live repair alone is overwritten by the next register re-import (any `occ upgrade` of the app re-unions), so the config must also be clean. Verified via `POST /api/objects/shillinq/AnalyticalDimension` (cost-center, no dataType, uppercase code) → 201. Durable full fix (prune the monolith / one canonical home per schema; OR-side replace-not-union guard) deferred to an opsx change per #359.

Gotchas hit: shillinq is served from the catch-all `openregister/custom_apps/shillinq` (NOT its individual mount — see [[nc34-double-background-jobs-crash]]), so config edits must be deployed there too. Codeberg API rejects issue bodies >~2KB (proxy 400/reset) — keep issue bodies concise. Re-seeding: rolling `installed_version` back + `occ upgrade` re-runs repair steps but forces maintenance mode + re-imports the register. Related: [[or-app-register-config-and-magic-tables]], [[or-seed-cli-gotchas]], [[json-merge-revalidate]] (JSON dup-key merges).
