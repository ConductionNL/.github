---
name: eslint-suppressions-and-local-vs-ci-deps
description: "eslint-suppressions.json --prune-suppressions run against the WRONG node_modules deletes entries CI still needs; and an autofix can rewrite translation KEYS"
metadata:
  node_type: memory
  type: reference
  hub: hub_quality-analysers-and-lint
  visibility: public
---

🔴🔥🔥 **`--prune-suppressions` IS ONLY AS RIGHT AS YOUR `node_modules`.**
2026-08-15, openbuild: I pruned using node_modules **copied from another
workstream's nc-vue upgrade branch**, where a rule did not fire. It deleted
suppressions CI still needed and turned a green PR red in a file I never
touched (`src/views/AutomationsPage.vue`).

🔑 **Reproduce lint with `npm ci` from the BRANCH'S OWN lockfile**, in a
container. Copying node_modules from a sibling checkout is copying a different
dependency tree — the classic LOCAL vs CI layer confusion.

🔑 **And reproduce against the MERGE**, not the branch: CI tests
`development + your branch`. My branch alone showed 0 errors; merging
development in reproduced CI's 7 exactly, because development had added a
violation to a file whose suppression COUNT my branch still pinned at the old
number.

## Unused suppressions FAIL the build
`eslint src` exits **2** with "There are suppressions left that do not occur
anymore" — so an autofix that resolves a suppressed violation breaks lint until
the file is pruned. Fix and prune go together.

## ⚠️ The NcButton autofix rewrites TRANSLATION KEYS
`@nextcloud/no-deprecated-library-props` migrates `type=` → `variant=` on
NcButton (fine, 9.9.0 supports it). The same `--fix` pass **also rewrites `...`
to `…` inside `t()` calls** — five keys in openbuild. That is a KEY RENAME: every
existing translation stops matching and Dutch users silently see English, and
**the l10n checker cannot see it** because it only reports keys MISSING from
en.json.

🔑 If you accept the ellipsis, **move the translations with the keys in ALL
language files** (38 in openbuild), not just en/nl. Reverting the ellipsis does
not work — the rule re-reports it.

⚠️ `eslint --fix src` in openbuild touches **~75 files**; do it as its own PR,
never inside a feature branch.
