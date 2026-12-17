---
name: conduction-website-deploy-topology
description: "How www.conduction.nl actually deploys — CF Pages (not the CI Worker), direct-upload via local wrangler, plus the BlogSeriesNav build break and branch-divergence trap"
metadata:
  node_type: memory
  type: reference
  originSessionId: d7fa8789-edbd-42ae-8aa4-058ea0a701aa
  hub: ops-incidents
  visibility: public
---

Deploy topology for the **conduction-website** repo (codeberg.org/Conduction/conduction-website), a Docusaurus site. Verified live 2026-06-30.

**Production is Cloudflare PAGES, not a Worker.** `www.conduction.nl` + `conduction.nl` + `academy/commonground/connext.conduction.nl` are all served by the CF **Pages** project **`conduction-website`** (direct-upload, `production_branch=main`, account `<cloudflare account id>`). Deploy = build locally then `npx wrangler pages deploy build --project-name=conduction-website --branch=main` (this is what "deploy with the local cloudflare cli" means). wrangler is OAuth-authed as ruben@conduction.nl (workers+pages write). Get the OAuth token for raw CF API calls via `grep -oP 'oauth_token\s*=\s*"\K[^"]+' ~/.config/.wrangler/config/default.toml`.

**The Codeberg Forgejo CI is a DIFFERENT, not-yet-cutover target.** `.forgejo/workflows/documentation.yml` (fires only on the `documentation` branch) builds + deploys to a **Worker** `conduction-website-docs` (Workers Static Assets, via `Conduction/.github documentation-deploy.yml@main`, secrets CF_API_TOKEN/CF_ACCOUNT_ID). That Worker is **NOT bound to the prod domain** — deploying to it does nothing for www.conduction.nl. The runner is **self-hosted and often offline** (Codeberg has no hosted CI); pushes/dispatch may sit unpicked. So Pages = live; the Worker is a parallel/migration target.

**Build-break trap (fixed 2026-06-30):** the swizzled `src/theme/BlogPostPage/index.jsx` imported + rendered `<BlogSeriesNav />` from `@conduction/docusaurus-preset/components`, but **no published preset version exports it** (checked 3.20.0–3.27.0). Since BlogPostPage wraps every blog/academy post, it threw `Element type is invalid … got: undefined` during SSG → **every** deploy failed silently from 2026-06-16 (commit acbcaaee) onward. Fix = delete the dead import + usage. Always `npm run build` locally (it runs the 15-check AI-baseline) before a prod pages deploy.

**Branch-divergence trap:** prod pages deploys are ad-hoc from whatever local checkout, so the live site can be built from a *feature* branch (e.g. `tutorial/data-pipeline-chain`), NOT `documentation`. Deploying a `documentation` build straight to prod can REGRESS live content that only exists on the feature branch. Before a prod deploy, union-merge the deploy branch with whatever commit prod was last built from (check via CF API `pages/projects/conduction-website/deployments?env=production` → `deployment_trigger.metadata.commit_hash`), build the union, then deploy. See [[union-merge-no-regression]] and [[json-merge-revalidate]].
