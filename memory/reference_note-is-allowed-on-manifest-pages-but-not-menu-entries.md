---
name: note-is-allowed-on-manifest-pages-but-not-menu-entries
description: A `_note` on a manifest MENU entry fails gate-22; only pages allow it.
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

`_note` is a first-class property of a manifest **page**, and is **forbidden on a
menu entry**. `$defs/menuItem` in `app-manifest-v2.schema.json` sets
`additionalProperties: false` and its property list is exactly:

`action children count dynamicSource href icon id label open order permission
pinned query route section tourId type visibleIf`

`$defs/page` sets `additionalProperties: false` too, but lists `_note`.

The failure looks like nothing at all until gate-22 runs, and its message names
only the index: `at /menu/4: must NOT have additional properties`. Cost one
round across seven apps on 2026-09-03 while rolling out ADR-114.

**How to apply:** put the rationale for a menu entry in the `_note` of the PAGE
it routes to, or in the commit message. Validate with
`node scripts/lib/check_manifest.js src/manifest.json` before pushing, and note
it reports `"status":"degraded"` (NOT a pass) when Ajv is unresolvable, which is
what a fresh worktree with no `node_modules` gives you. See
[[reference_a-fleet-tally-that-drops-to-all-zero]] for the same shape.

Related: [[app-chrome-seven-items]].
