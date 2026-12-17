---
name: docs-deploy-documentation-branch
description: "SUPERSEDED for portaliq (and likely others): docs now publish on push to main (was development until 12 Dec) via GitHub Actions, and [skip ci] merges SKIP that publish; dispatch documentation.yml by hand"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4e0e27b-5553-4e68-a64c-51aa038108f5
  hub: hub_release-and-branch-protection
  visibility: public
---

**UPDATE 2026-12-17 (verified on portaliq):** since the 12 Dec cut-over to `main`, portaliq's `documentation.yml` triggers on push to **`main`** (paths `docs/**`), not development; runs on main are green and the live sitemap (portaliq.conduction.nl) matches the repo (57 operations pages, 6 tutorials). Dispatch with `--ref main`. Still wrong on the live site: landing page, intro and site title are the untouched "Nextcloud App Template" scaffold, `editUrl` points at the locked `development` branch, and internal audit pages (fleet-drift-deeper, fleet-extras-audit, canonical-files) are published.

**UPDATE 2026-12-07 (verified on portaliq, superseded by the 12-17 note above for the branch):** the June `documentation`-branch model is gone there. `.github/workflows/documentation.yml` publishes to the Cloudflare worker `portaliq-docs` on **push to `development`** (reusable `ConductionNL/.github/.github/workflows/documentation.yml@main`; it publishes only on push, schedule or workflow_dispatch). 🔴 **Merges carry `[skip ci]`, so the push never runs and merged docs stay offline**: the editor and Woo tutorials (#3941, #3968) were merged but 404 on portaliq.conduction.nl. 🔑 After merging docs: `gh workflow run documentation.yml -R ConductionNL/<app> --ref development`. portaliq got the `workflow_dispatch:` trigger in #3972; another app whose caller lacks it needs that one-line PR first. Check other apps' callers before assuming the model below.

FLEET MODEL (historic) (rolled out 2026-06-08): every Conduction docs site deploys to Cloudflare ONLY from a dedicated **`documentation` branch**, so doc edits never trigger the semantic-release processes on main/development and code releases never trigger doc builds.

`.forgejo/workflows/documentation.yml` standard (same file on every branch; only fires for `documentation`):
```
on:
  push: { branches: [documentation] }
  pull_request: { branches: [documentation] }
  workflow_dispatch:
jobs: build(uses .github/.forgejo/workflows/documentation-build.yml@main, source-folder: <docs|.>) ; deploy(uses documentation-deploy.yml@main, if not PR, cf-project-name: <repo>-docs)
```
- **No cron** (was `0 4 * * *` on the default branch → removed; deploys happen on push to `documentation`).
- Trigger is `[documentation]` ONLY → pushes to main/development/beta/default do NOT fire it.
- `source-folder`: `docs` for most; **`.` (repo root) for conduction-website + openwoo-app-website** (their docusaurus project is at root, `docs/` is just content).
- The build reusable trusts the checkout (`git config --global --add safe.directory '*'`) to avoid docusaurus sitemap-lastmod "dubious ownership" failures in the container.
- TO PUBLISH docs: push/merge into the repo's `documentation` branch (which auto-deploys). Seed/refresh: `documentation` was reset from `development` for product repos (where docs live), from `main` for the ExApp/woo set.

Rollout (32 docs repos, via /tmp/docroll.py): 17 product repos seeded `documentation`←`development` (opencatalogi, openconnector, openregister, docudesk, decidesk, doriath, larpingapp, launchpad[cf=mydash-docs], nldesign, openbuild[cf=openbuilt-docs], pipelinq, planix, procest, scholiq, shillinq, softwarecatalog, conduction-website[src=.]); 8 ExApp/woo seeded ←`main` (OpenAnonymiser_light, financeq, openklant, opentalk, openzaak, purchaseq, valtimo, openwoo-app-website[src=.]); zaakafhandelapp docs live only on `documentation` (kept, trigger fixed). 6 repos have the workflow but NO docusaurus site → triggers neutralized to `[documentation]` (dormant, no deploy) + FLAGGED to create docs or remove the workflow: conduction-components, conduction-theme, design-system, hrmq, nextcloud-vue, tilburg-woo-ui. Skipped meta/template: .github, nextcloud-app-template, nextcloud-vue-old, app-versions. Deploys auto-triggered by the documentation PUTs queue on the saturated codeberg-medium pool and drain over time. proven green earlier: openwoo run 22. See [[codeberg-actions-stuck-reusable-uses]].
