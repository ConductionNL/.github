---
name: openbuilt-chain-decisions
description: Three architectural decisions locked after architect-review surfaced inconsistencies across the OpenBuilt chain — version, i18n style, register model.
originSessionId: d4214215-8c5f-4b8c-9c41-1f8fc0e72981
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
After the 9-spec OpenBuilt chain was applied in parallel by separate subagents, a cross-spec architect review on 2026-05-11 surfaced inconsistencies. The user locked three decisions to resolve them before any chain spec merges.

**1. Canonical `@conduction/nextcloud-vue` version: `^1.0.0-beta.31`** (post-#2 merge). Specs #4/#5/#8/#9 regressed the dep to ^0.1.0-beta.3 because they branched off `development` instead of `feature/apply-bootstrap-openbuilt-core`. Those four MUST rebase + restore the bumped dep. Bootstrap stays on beta.30 until #2 publishes beta.31.

**2. i18n key style: plain English keys** (`t('openbuilt', 'Schemas')` → `"Schemas": "Schemas"` in en.json, Dutch translation in nl.json). Matches bootstrap + most specs + Nextcloud convention. Specs #6 (versioning) and #7 (rbac) shipped dotted keys (`openbuilt.versionHistory.rollback`) — they must be refactored before merge. The exception is i18n keys persisted as DATA in seed records (e.g. `openbuilt.helloworld.menu.messages` in the seeded manifest) — those stay dotted because they're stable identifiers in the DB.

**3. Register model: hybrid.** System bookkeeping schemas (`Application`, `BuiltAppRoute`, `ApplicationVersion`, `ApplicationTemplate`, `ExportJob`, permissions records, audit records) live in the shared `openbuilt` register. Citizen-developer-authored user schemas live in per-app registers `openbuilt-{slug}`. Spec #4 (schema-editor) currently hard-codes per-app only; needs awareness of which side of the line a schema belongs on. Specs #6/#7/#8/#9 currently assume shared-only; need awareness too. Each spec's design.md must document which register its new schemas land in.

**How to apply:** Treat these as binding for any new OpenBuilt-chain work. When reviewing any of the 8 open chain PRs, flag deviations as REQUEST_CHANGES. When a new chain spec is drafted (e.g. chain #10), the proposal.md MUST state which side of the hybrid model new schemas land in.
