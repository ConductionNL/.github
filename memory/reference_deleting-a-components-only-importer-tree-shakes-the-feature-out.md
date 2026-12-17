---
name: deleting-a-components-only-importer-tree-shakes-the-feature-out
description: "Removing a bespoke wrapper component orphaned the forms it imported, so webpack tree-shook them and the bundle silently lost the feature while the source still had it."
metadata:
  node_type: memory
  type: reference
  originSessionId: c87985f6-fc3c-4c6e-a61f-2104225cda68
  modified: 2026-08-31T08:37:17.428Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

🔴🔥 **DELETING A COMPONENT'S ONLY IMPORTER DELETES THE FEATURE, SILENTLY.** The source keeps the code, lint stays clean, the build exits 0, and the bundle no longer contains it.

Measured 2026-08-31 on pipelinq. `DashboardHeaderActions.vue` was replaced with declarative manifest `headerActions`, so it was deleted. It had been the **only** importer of `LeadCreateDialog` / `RequestCreateDialog`, and those were the only importers of `LeadForm` / `RequestForm` — where the whole client-create + contact-cascade feature had just been built. Webpack tree-shook the chain out. `npm run build` reported **0 errors**.

🔑 **The instrument: grep the BUILT BUNDLE for a string only your change introduces.**

```bash
grep -rl "lead-form-contact" js/     # 0 files  ← the feature is not shipped
```

Do not grep `src/`; it will happily confirm code that no longer reaches a browser. Two traps sat next to this one:
- the bundle **grew** (3.3MB → 6.1MB) from an unrelated dependency bump, so size was no signal;
- a marker that WAS present in an earlier build had silently gone, so "it worked before" was no signal either.

⚠️ **`git grep` for the importer before deleting any component.** `grep -rn "<Name>" src/ | grep -v "the file itself"` — an empty result means you are about to orphan whatever it imported, not that the component is safely unused.

Related: [[a-refactor-dropped-a-merged-behaviour-change]] · [[i-measured-the-wrong-version-three-times]] · [[a-schema-with-no-writer]].
