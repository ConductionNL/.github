---
name: prettier-check-is-a-separate-ci-gate-from-eslint
description: launchpad CI runs prettier --check as its own job, so npm run lint and stylelint passing locally does not mean the format gate passes
metadata:
  type: reference
  node_type: memory
  hub: hub_quality-analysers-and-lint
  visibility: public
---

launchpad's `Code Quality` pipeline has a **`Frontend Check (format)`** job that
runs:

```
prettier --check "**/*.{js,ts,vue,css,scss}"
```

This is a DIFFERENT gate from `Vue Quality (eslint)` and
`Vue Quality (stylelint)`. All three can disagree.

Measured 2026-08-19: after the tile-search-widget work, `npm run lint` exit 0,
`npm run stylelint` exit 0, 682 unit tests green — and CI still failed on
format, flagging 8 files, every one of them a file that work had created or
edited. The miss was invisible locally because I only ever ran lint+stylelint.

🔑 **Before pushing frontend changes, run `npm run format` too** (`format:fix`
to repair). It only rewrites files that are actually off-style, so the diff
stays scoped to what you touched.

Related: [[always-fix-preexisting]].
