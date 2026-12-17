---
name: oc-mapping-literal-leak
description: OpenConnector mapping — absent source key on a bare dot-path writes the LITERAL path string into the target; use |default() Twig form
metadata:
  node_type: memory
  type: reference
  originSessionId: bfd70571-4335-47cf-a887-5165737ba5e0
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

In OpenConnector `sourceTargetMapping`, a bare dot-path value (e.g. `procedure.omschrijving`) whose key is ABSENT in the source object does not resolve to null — the **literal path string** lands in the target field (live-observed: `tender.procedure = "procedure.omschrijving"` for a TenderNed market consultation lacking that key).

**How to apply:** for any source field that can be absent, use the Twig form `{{ path.to.field|default('') }}` in mappings instead of the bare dot-path. Upstream: openconnector#95 (also notes the `synchronizeContract()` skip-vs-update optimization not triggering despite identical originHash). TED POST-body engine gap = openconnector#94. Found 2026-07-05 during spectr wave-1 live verification. [[spectr-nextcloud-replatform]]
