---
name: a-schema-rename-that-moves-the-declaration-but-not-the-urls
description: Namespacing a colliding schema slug moved the declaration and the repair step but not the nine frontend URLs, breaking the page in production
metadata:
  type: reference
  node_type: memory
  hub: hub_blast-radius
  visibility: public
---

buildiq#686 renamed `agent` to `buildAgent` (hermiq declares an `agent` too, and
a slug is global on a shared OpenRegister). It moved the schema declaration and
shipped a repair migration. It did NOT move the nine URLs that READ them.

So `AgentsPage.vue` requested `/apps/openregister/api/objects/buildiq/agent`
against a slug nothing answers to: the page rendered "Could not load agents." and
an empty list on `development`, and saving failed the same way. **Not a
test-only defect** — the two failing e2e were the symptom.

**Why:** the rename checklist covers the declaration, the seed and the repair.
The consuming URLs are a separate class and are easy to miss because they are
string literals in `.vue` files.

**How to apply:** after any slug rename, `grep -rn "objects/<app>/<oldslug>\b"`
across `src/ lib/ tests/`. Two literals legitimately STAY: the constant naming
ANOTHER app's schema (`FlowAndAgentExportBundler::HERMIQ_AGENT_SCHEMA`) and the
repair's `OLD_SLUG`. A unit test caught me renaming the first one.

⚠️ **A substring mock stops matching and does not fail.** `AgentsPage.spec.js`
dispatched on `url.includes('/agent')`, which does not match `/buildAgent`. It
fell through to the default empty page, so the component rendered its empty
state and three assertions failed somewhere else entirely. Match the SLUG, not a
substring of it.

Related: [[renaming-a-schema-slug-has-nine-hiding-places]],
[[the-seed-required-schema-list-is-a-slug-renames-ninth-hiding-place]],
[[counting-schema-collisions-was-wrong-three-times]].
