---
name: phppresentation-cannot-install-next-to-openregister
description: "No released phpoffice/phppresentation version is compatible with OpenRegister's phpspreadsheet, so openregister #4077 reads .pptx with ZIP and XML instead"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

2026-09-27: adding `phpoffice/phppresentation` to OpenRegister failed dependency resolution against its phpspreadsheet version; no released version fits. openregister #4077 reads .pptx with the ZIP and XML tooling already present. phpword is fleet-wide; phppresentation is in no repo.

**How to apply:** do not plan a phppresentation dependency in OpenRegister or apps that load next to it.
