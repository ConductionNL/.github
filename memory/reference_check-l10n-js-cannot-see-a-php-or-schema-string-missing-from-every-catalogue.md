---
name: check-l10n-js-cannot-see-a-php-or-schema-string-missing-from-every-catalogue
description: "Every vendored check-l10n.js computes missing strings only from t() calls in src/, so a PHP or schema string absent from every catalogue never shows; hydra gate 117 replaced it (Sep 2026)"
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-detection-logic
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- A PHP `t()` string can only suppress an "unused" warning, never create a "missing" one. In filinq on 19 Sep 2026, 21 new strings reached nl and never en while the leg stayed green.
- Measured that day: 18 copies in 15 repos, 13 distinct versions, all blind the same way.
- Ruben decided (19 Sep) to promote the check into hydra-gates: gate 117 in ConductionNL/.github, warn-only, reading four sources. First live numbers: 368 missing strings on opencatalogi, 1,273 on openregister.

**How to apply:** a green check-l10n says nothing about PHP or schema strings; use gate 117 or check the catalogue directly.

Related: [[l10n-runtime-json-and-dynamic-key-blindspot]]
