---
name: a-vue-number-input-hands-back-a-number-so-trim-throws
description: "Vue gives a type=number input's v-model value back as a Number, so calling .trim() on it throws a TypeError and the save silently does nothing"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

27 Sep 2026, versioniq#468 (InstanceSettingsPanel): the settings form called `.trim()` on every field before saving. For the numeric fields (audit retention days, cached versions per app) `.trim()` threw and nothing was saved. The component spec caught it; backend tests were green.

**How to apply:** normalise with `String(value).trim()` or check `typeof` first; a component test that sets a numeric input is the cheapest catch.
