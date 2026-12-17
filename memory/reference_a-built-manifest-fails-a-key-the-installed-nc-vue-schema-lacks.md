---
name: a-built-manifest-fails-a-key-the-installed-nc-vue-schema-lacks
description: "check:manifest on src can pass while the BUILT full and simple manifests fail validation against the installed nc-vue schema, so a head that uses a key from an unreleased nc-vue must be held, and the shipped schema copied into tests/schemas on the bump."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

30 Oct 2026, dossiq b63 and b66. A tenant head used `headerMetaCounts.organisations: {entitySource}` and a `pill` header format. `validate-manifest` / `check:manifest` on src passed, but 3 vitest specs (landingViews, simpleCasePage, simpleListAndDashboard) that build the full and simple manifests and validate them against the INSTALLED nc-vue schema (2.163.0) failed, so the integrator dropped the head. The lane had only validated src/manifest.json.
- The schema is also hand-copied in `tests/schemas`; a hand-added enum ("pill") hid the gap until the real schema was copied in.
**Why:** a key the lane saw "already in nc-vue since 24t1g" was in the runtime, not in the shipped schema.
**How to apply:** for any head that adds a manifest key, run the three built-manifest specs against the installed nc-vue, not only check:manifest. If the key needs a newer nc-vue, mark the head HELD for that release. On the bump (`^2.164.0`), copy `node_modules/@conduction/nextcloud-vue/src/schemas/app-manifest-v2.schema.json` into tests/schemas rather than patching it, then run check:manifest.

Related: [[hydra-gates-validate-manifests-against-their-own-schema-copy]]
