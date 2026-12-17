---
name: nextcloud-vue-pr-needs-check-docs-jsdoc-docs-fresh-and-a-build-before-jest
description: "A nextcloud-vue PR that adds a prop, slot or event is red on four docs-side checks that jest and eslint never run, and merge commits plus the packaging spec add two more surprises."
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Met by the round6 library lanes (Oct 2026). Run these locally before saying "green":
- `npm run check:docs` fails when a new prop/key is not named in the component's own `.md` (`src/components/<X>/<X>.md` and `docs/components/cn-<x>.md`). Add the prop row, not just code.
- `node scripts/check-docs-fresh.js` compares against the COMMITTED tree: after `prebuild:docs` regenerates `docs/components/_generated/*`, commit the regenerated pages or it exits 1.
- `npm run check:jsdoc` wants `@slot` comments in templates and `@event` JSDoc on a small method that calls `$emit` (a docblock above an inline `$emit` is not picked up). stylelint `property-no-deprecated` rejects `clip: rect(0 0 0 0)`; use `clip-path: inset(50%)`.
- A merge commit's pre-commit hook rewrote every `_generated` page (about 6,500 lines removed). Restore them in the next commit; the final diff against development should list only the pages your change touches. Regenerate with `prebuild:docs`, never hand-merge.
- `tests/packaging/subpath-exports.spec.js` runs `npm run build` inside jest when `dist/` is missing (hidden second build, and ENOSPC on a full disk). Build first, then jest.
- The Docs deploy failure on main was MDX, not a library version: bare `<tag>` text, `|` inside a code span in a table cell, and `{label}`/`{title}`/`{file}` braces in hand-written docs are evaluated as expressions. Escape them.
**Why:** each of these shipped a PR "green locally" that CI then reddened.
**How to apply:** make `check:docs`, `check-docs-fresh`, `check:jsdoc` and stylelint part of local green for every nextcloud-vue PR; after a merge of development, inspect `git diff --stat origin/development -- docs/components/_generated`.

Related: [[a-symlinked-node-modules-turns-a-first-party-sweep-into-a-false-red]] [[a-css-class-rename-in-a-shared-lib-breaks-consumers-silently]]
