---
name: seeded-refs-are-slugs-so-uuid-filters-render-empty
description: A widget filtering child rows by the parent UUID finds nothing when the rows were seeded — OR's importer stores $ref values as raw slugs; the widget renders an empty shell, not an error
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  visibility: public
---

# Seeded `$ref`s are SLUGS, so a UUID filter renders an empty widget

2026-08-19, decidesk register-detail-optimisation. `RegelingDetail`'s
new version-timeline widget rendered its heading and nothing else.

- Widget filtered `regeling-versie` by `{ regulation: <parent UUID> }`.
- The seeded rows hold `regulation: "afvalstoffenverordening-amsterdam"`
  — the parent's **slug**, because OpenRegister's seed importer stores
  `$ref` values as raw slug strings instead of resolving them to UUIDs.
- Result: zero matches, no error, no empty-state distinction. The widget
  looked "wired but empty", which reads as *no data exists* rather than
  *the query is wrong*.

**Fix shape:** query by id, and if the result is empty and the parent has
`@self.slug`, retry once on the slug. (Applied to both
RegisterVersionTimelineWidget and DelegationChainWidget.)

**Why nothing caught it:** vitest unit tests pass fixtures directly;
Ajv/manifest validation reads files; the hydra gates read files. Only a
RENDERED page against SEEDED data exposes it — and the first e2e attempt
blamed load, then blamed rendering. The parent object's own detail page
looked perfect.

🔑 **When a list widget is empty, ask what SHAPE the stored ref has
before concluding there is no data** — `GET .../objects/<reg>/<schema>`
and look at the raw ref value.

Related: [[or-aggregation-dialect-silently-discarded]] (same importer
quirk, first noted), [[deferred-register-import-invalidates-every-e2e]],
[[decidesk-back-to-six]].
