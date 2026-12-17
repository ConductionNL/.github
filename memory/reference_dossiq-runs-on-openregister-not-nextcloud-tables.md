---
name: dossiq-runs-on-openregister-not-nextcloud-tables
description: "Pitch trap: dossiq's data layer is OpenRegister and its code has no Nextcloud Tables reference; its visual flow editor is specified but not built, while the CMMN engine is in the code despite the register saying specified."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: c87fb637-79f0-48c9-97bf-63f8d4fe9caf.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Checked against the dossiq code and capability register on 2026-10-12, while writing pitch docs:
- Ruben's brief said "we build dossiq on Nextcloud Tables". The code contains no Tables reference; the architecture rule names OpenRegister as the data layer. What is true: OpenRegister can expose a Tables table as a read-only register.
- The visual flow editor ("flow builder") is in the capability register as specified, not built. Safe wording: "flows per case type" (phases, rules, decision tables, automatic actions).
- CMMN is also marked specified in the register, but the engine is in the code with its own routes, so it may be named.
- No source was found that Schleswig-Holstein uses Tables itself; what is sourced is that they replace SharePoint with Nextcloud and that Nextcloud positions Tables as a SharePoint replacement.

**How to apply:** before any external dossiq claim, verify it in code, not only in the capability register (which lags in both directions). Flag deviations from Ruben's wording to him instead of silently repeating them.

Related: a private note, [[tables-virtual-register-2026-07-09]], [[nc-tables-runs-on-itself-and-grows-only-on-api-v2]]
