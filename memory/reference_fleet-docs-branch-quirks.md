---
name: fleet-docs-branch-quirks
description: Per-repo branch and path quirks for the 18-property docs fleet rollout. Catches that bite every sweep until you remember them.
metadata:
  node_type: memory
  type: reference
  originSessionId: 9f3ddd22-0fd9-4706-a71a-d1c2d2e11d2e
  hub: evergreen-refs
  visibility: public
---

Per-repo deviations from the standard fleet-rollout pattern (clone --branch=development, edit docs/src/pages/, PR, sync development → documentation). Verified during the #80 SEO title fix sweep on 2026-05-19.

## The standard pattern

- Code on `development`, docs deploy from `documentation`
- Edit on a feature branch off `development`, merge to `development`, then open a `development → documentation` sync PR to fire the deploy
- File lives at `docs/src/pages/index.js`

## The quirks (per repo)

### ConductionNL/openregister
- **No `development` branch.** Deleted after PR #1585 merged on 2026-05-19 (the previous sync PR). Only `documentation`, `main`, plus a graveyard of `backup/development`, `old-development`, `fix/broken-development`.
- Branch off `documentation` directly and target `documentation` in the PR. One-shot edit + deploy.

### ConductionNL/nextcloud-app-template
- **No `documentation` branch.** This repo deploys docs from `development` (single-branch model).
- Standard edit on development, merge, done. No sync PR needed.

### ConductionNL/zaakafhandelapp
- **`docs/` tree only exists on `documentation` branch**, not on `development`.
- Branch off `documentation` and target `documentation`. No sync PR needed.

### ConductionNL/larpingapp
- **Canonical repo is `ConductionNL/LarpingNextApp`** (renamed; `larpingapp` slug still redirects on the gh API but the canonical name is what you see in URLs after the redirect).
- Path is standard: `docs/src/pages/index.js` on `development`.

### ConductionNL/planix
- Path is **`docs/src/pages/index.js`** on `development`, *not* `docusaurus/src/pages/` as some older notes claim. The `docusaurus/` folder may still exist in old local apps-extra/ checkouts but is not the deploy source on the canonical repo.

### ConductionNL/conduction-website
- Root-level package.json (no docs/ subdir). Out of scope for the per-app docs fleet but listed here so it doesn't sneak into a per-app sweep agent.

## How to apply this

Before dispatching a fleet sweep agent for an unfamiliar repo, run:
```bash
gh api repos/ConductionNL/<slug>/branches/development --jq '.name' 2>&1
gh api repos/ConductionNL/<slug>/branches/documentation --jq '.name' 2>&1
gh api repos/ConductionNL/<slug>/contents/docs/src/pages/index.js?ref=<branch> --jq '.size' 2>&1
```
A 404 on any of those means the standard recipe needs adaptation — see the deviations above.

Related: [[canonical-repo-not-local-checkout]] (apps-extra/<slug> may be stale, on a personal fork remote, or on a non-standard path; verify against the canonical before fleet ops).
