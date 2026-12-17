---
name: mydash-no-or-dependency
description: Original guidance kept mydash standalone; ADR-036 (merged 2026-05-19) reverses this and stores per-user dashboards in OR. This memory now documents the supersession.
originSessionId: dd8520b9-7abd-4b95-9267-39346f76b5f7
metadata:
  type: feedback
  node_type: memory
  hub: hub_history
  visibility: public
---

**Status: SUPERSEDED 2026-05-19 by ADR-036 + Phase 1e mydash runtime-manifest decision.**

Mydash now stores per-user dashboards as OpenRegister objects (schema `mydash/dashboard`) and lists `openregister` in `manifest.dependencies` / `appinfo/info.xml`. The runtime-manifest endpoint `GET /api/manifest` reads from OR via `ObjectService`. This is the canonical pattern OpenBuilt-built apps inherit.

## Why the reversal

The original constraint (mydash standalone, no OR install dep) was sound when mydash had its own NC database tables and OR was optional. ADR-036's runtime-manifest pattern explicitly puts per-user dashboard JSON in OR — that IS the storage contract. Keeping mydash off OR would make it the one app that can't use the v2 runtime pattern, defeating the point.

The replacement reading: mydash + OR are tightly coupled by design. OpenBuilt + future user-built apps will follow the same shape.

## What still applies

- Mydash's BI/charting features (reading other apps' data for visualisation) still go via OR's GraphQL endpoint at runtime. That part of the original guidance — *no PHP-level imports of `OCA\OpenRegister\*` for runtime data display* — survives.
- The new dependency is for **dashboard storage**, not for runtime data reads.

## How to apply going forward

- mydash's `appinfo/info.xml` `<dependencies>` SHALL list `openregister`
- mydash's `manifest.dependencies[]` SHALL include `openregister`
- `lib/Settings/mydash_register.json` defines the canonical `mydash/dashboard` OR schema
- `ManifestController` reads dashboards via `ObjectService::findAll(register: 'mydash', schema: 'dashboard', owner: $user)`
- Charts and other BI features that pull data from other apps still use OR's GraphQL endpoint — they don't add new install-time dependencies

## Related

- [hydra ADR-036](https://github.com/ConductionNL/hydra/blob/development/openspec/architecture/adr-036-universal-widget-manifest.md) — Universal Widget Manifest decision 8 (runtime-manifest pattern)
- Pre-2026-05-19 PRs that enforced the old rule remain valid for their time; new work follows ADR-036.
