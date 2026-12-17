---
name: website-deploy-pipeline-facts
description: "How www.conduction.nl deploys, why its CI deploys failed silently for days, and the preset release path that was broken by a workflow rename."
metadata:
  node_type: memory
  type: reference
  originSessionId: 958dd0fb-f46e-4571-af37-7d650b0ea74a
  modified: 2026-08-18T17:43:39.818Z
  hub: hub_git-safety
  visibility: public
---

**www.conduction.nl** = Cloudflare Pages project `conduction-website` (account <cloudflare account id>; also serves conduction.nl, academy., commonground., connext.). Deploy = `.github/workflows/deploy.yml` on push to `development`, `wrangler pages deploy build --branch main` (the `--branch main` is load-bearing: any other branch name = throwaway preview). **PR runs skip the deploy step** (`if: github.event_name != 'pull_request'`) — a green PR check proves build+e2e only, never a deploy. There is NO staging: merge to development = production.

**2026-08-18 incident:** every push/schedule deploy had failed since ≥15 Aug because the repo had ZERO secrets (`CLOUDFLARE_API_TOKEN`/`ACCOUNT_ID` never set after some migration); nobody noticed because PR runs stayed green. Fixed ACCOUNT_ID same day; API token (Pages:Edit) had to be created by Ruben in the CF dashboard. Local fallback that works: `npx wrangler pages deploy` with the OAuth login (ruben@conduction.nl) present in WSL (`~/.config/.wrangler`).

**@conduction/docusaurus-preset releases:** design-system `release-npm.yml` (semantic-release, OIDC trusted publishing, Node 24 + `NPM_CONFIG_PROVENANCE`). Broken 3 Aug–18 Aug because the npm trusted publisher pointed at the DELETED workflow filename `publish-packages.yml` — npm matches the filename literally; fix was editing one field to `release-npm.yml`. Check a release by `npm view` (registry version) and the moved git tag, never the run colour. nextcloud-vue `release.yml` is the org's working reference. design-system main is guarded by org rulesets requiring `branch-protection / check-branch` + `quality / Quality Report`; the repo lacked those caller workflows until PR #42 (so PRs needed admin bypass).

WSL npm token: `~/.npm-token` (granular, rw on the preset, publishes without OTP) — works via `NPM_CONFIG_USERCONFIG` with `//registry.npmjs.org/:_authToken=${NPM_TOKEN}`; bare env var alone does NOT authenticate. Related: [[semrel-green-release-publishes-nothing]].
