---
name: dutch-english-vocabulary
description: "Dutch→English vocabulary programme (08-14) — ✅ COMPLETE"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  visibility: public
---
# Dutch→English vocabulary programme (08-14) — ✅ COMPLETE

> Split out of MEMORY.md 2026-08-15. Tranche 1 = 15 PRs; tranche 2 = 5 apps,
> 327 names. Every line keeps its own topic-file link.

- 📋 [rename-crossing-boundaries](reference_rename-crossing-boundaries.md) · [renaming-a-VALUE](reference_renaming-a-value-not-a-name.md) · [three-detectors](reference_three-detectors-for-one-question.md) · [property-name-rarely-only-that](reference_a-property-name-is-rarely-only-that.md).
- 🔴🔥🔥🔥 **THE SAME WORD CAN BE TWO VOCABULARIES** — `intern` is an app `direction` value AND a statutory ZGW value (exempt). 🔑 **scope a value migration to the COLUMN, never the word.**
- 🔴🔥🔥🔥 **A rename breaks every boundary where the name is a CONTRACT** — wire payloads, DB columns, `routes.php`, config keys, schema slugs, enum VALUES; **none caught by php -l/phpstan/psalm/phpcs**. 🔴 **The dangerous half of a VALUE rename is the READ** — a filter on the new value returns **null, not an error**. 🔴 **`(?![A-Za-z0-9_])` excludes the `Test` suffix** → 103 tests silently stopped running.
- 🔴🔥🔥 **l10n: the checker reads `en.json`, NC loads `<lang>.js`** — a json-only edit **passes CI and still shows English to Dutch users**. ⚠️ **`npm install` rewrites an exact pin to `^`.**
