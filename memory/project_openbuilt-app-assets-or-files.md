---
name: openbuilt-app-assets-or-files
description: "Pointer to openbuilt ADR-001 — app assets (icons, future files) live as OpenRegister files-attached-to-object, not inline or in a separate file store"
metadata:
  node_type: memory
  type: project
  originSessionId: 52d0141b-49b2-4aa2-a395-82e3dc9c8f40
  hub: hub_programmes
  visibility: public
---

OpenBuilt virtual-app assets (nav icons, dark-mode variant, future logos/banners/document templates/user uploads) are stored as **OpenRegister files-attached-to-object** bound to the `application` register record.

**Authoritative source:** [openbuilt/openspec/architecture/adr-001-app-assets-via-openregister-files.md](../../../nextcloud-docker-dev/workspace/server/apps-extra/openbuilt/openspec/architecture/adr-001-app-assets-via-openregister-files.md). Read the ADR for full context, rationale, and trade-offs — do not duplicate the reasoning here.

**How to apply:** When specifying any openbuilt feature that touches per-app asset bytes (icons, logos, banners, templates, uploads), default to OR-attached files and reference assets in the manifest by `{ref: "filename"}` rather than inline bytes or `/img/` paths. Same rule applies to the exporter: bundle the OR file blobs in the tarball; the generated app re-seeds them via OR on install.

See also [[architectural-decisions-belong-in-adrs]] for the general rule that produced this pointer.
