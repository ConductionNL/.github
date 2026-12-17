---
name: slo-curriculum-api-needs-a-registered-key
description: "SLO's opendata.slo.nl curriculum API (kerndoelen, examenprogramma's) is CC-BY 4.0 but every JSON call needs a registered e-mail plus API key; SBB MBO dossiers and SFIA have no usable open licence"
metadata:
  type: reference
  node_type: memory
  hub: evergreen-refs
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Probed 2026-09-27 for learniq curriculum coverage.

- `opendata.slo.nl` REST API, CC-BY 4.0 (Stichting Leerplan Ontwikkeling): kerndoelen PO and onderbouw-VO, examenprogramma's, leerdoelenkaarten. Every JSON call answers 401 without a registered e-mail + API key sent as HTTP Basic. Do not use the shared token embedded in SLO's public JS.
- `/uuid/` hides the kernzin level of the renewed kerndoelen; read `/tree/{id}` instead.
- SBB kwalificatiedossiers (MBO): XML/portal export only, no confirmed open licence; check before building an importer.
- ESCO is EUPL 1.2. SFIA needs a paid corporate licence and cannot be redistributed commercially.
- Adapter: integriq #2198, `lib/Adapters/Slo/`, ships dormant until a key is registered.
