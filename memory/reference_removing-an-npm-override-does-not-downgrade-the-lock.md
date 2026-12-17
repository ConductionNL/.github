---
name: removing-an-npm-override-does-not-downgrade-the-lock
description: "npm install never downgrades an already-locked version, so deleting a bad override leaves it pinned and the same failure repeats — and npm audit is happy with a tree whose build is broken"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-26T10:22:08.142Z
  hub: hub_quality-analysers-and-lint
  visibility: public
---

🔴🔥**DELETING AN `overrides` ENTRY DOES NOT UNDO IT — `npm install` WILL NOT
DOWNGRADE A VERSION ALREADY IN THE LOCK.**

Docs-site override work on openregister 2026-08-26. An override bumped `webpack`
5.98.0 → 5.109.2 within the same major; the build died:

    ValidationError: Progress Plugin has been initialized using an options
    object that does not match the API schema

(webpackbar 6.0.1 expects the older webpack API.) I removed the `webpack`
override and reinstalled — **identical failure**, because the lock still said
5.109.2. Only `git checkout -- package-lock.json` + `rm -rf node_modules` +
reinstall put it back to 5.98.0.
🔑**To retract an override you must restore the lock, not just edit the manifest.**

## The bigger lesson: audit ≠ build

🔴🔥**`npm audit` WAS PERFECTLY HAPPY WITH BOTH BROKEN TREES.** It counts
advisories; it does not run the build. Two different overrides broke the site
and the audit number improved each time:

| | advisories | build |
|---|---|---|
| baseline | 69 (3 critical) | ✅ 553 pages |
| with overrides | 37 (0 critical) | ❌ exit 1 |

🔑**A DEPENDENCY CHANGE IS ONLY VERIFIED BY BUILDING.** Same shape as the
`js-yaml` case on buildiq: overriding 3.14.2 → 4.3.1 removed `safeLoad`, which
`gray-matter` still calls; audit clean, build dead.
See [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## What actually works

- Compute overrides **per app** — trees differ. buildiq's safe set broke
  openregister (`brace-expansion`, `minimatch` are multi-major there).
- **Skip any package resolving to more than one major** in that tree; forcing one
  version collapses the older consumer.
- **Never override core build tooling** (`webpack`) even within a major.
- Always run a **control build without the change** first — I diagnosed a
  pre-existing breakage for an hour before proving the baseline built fine.

## Fleet context

The docs sites are the largest single source of dependabot alerts (84 of
buildiq's 122; 128 of openregister's 217). None are fixable by upgrading —
`npm audit` reports `fixAvailable:false` across the whole `@docusaurus/*`
cascade, and a lockfile refresh changes nothing because it is already at the
newest in-range versions. They are **build-time only**: webpack-dev-server,
babel, launch-editor never ship in the generated static site.

✅ buildiq shipped (#467): 58 → 30, both criticals cleared, build verified at 47
pages. ⚠️ openregister resisted the same treatment.

⚠️**openregister's `Documentation` workflow only triggers on a `documentation`
branch**, so the docs build is NEVER exercised for `development` — last run
2026-05-25. A broken docs build there is invisible.
