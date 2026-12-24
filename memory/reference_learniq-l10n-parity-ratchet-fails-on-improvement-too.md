---
name: learniq-l10n-parity-ratchet-fails-on-improvement-too
description: "learniq's l10n parity ratchet (#1329, baseline l10n/.l10n-parity-baseline.json) fails on any new nl gap or lost translation and also on an improvement until the baseline is rewritten"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-scope-and-baselines
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

learniq #1329, about 2026-09-29. 1,667 missing translations per locale were recorded as the starting baseline, not fixed. Any change in either direction fails until `l10n/.l10n-parity-baseline.json` is rewritten.

**How to apply:** land it last among PRs touching l10n, and rewrite the baseline after merging development.
