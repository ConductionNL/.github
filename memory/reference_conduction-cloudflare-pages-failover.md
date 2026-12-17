---
name: conduction-cloudflare-pages-failover
description: How the whole *.conduction.nl fleet was failed over to Cloudflare Pages/Workers during a GitHub Pages outage; reusable playbook + gotchas.
metadata:
  node_type: memory
  type: reference
  originSessionId: c4138105-dac0-40db-b708-c638eddd21a9
  hub: ops-incidents
  visibility: public
---

2026-05-26: during a prolonged GitHub Pages outage (see [[github-pages-cname-drop-recovery]]) the entire `*.conduction.nl` fleet (26 domains) was temporarily moved off GitHub Pages onto **Cloudflare Pages** (and Workers for the overflow). DNS for conduction.nl is on Cloudflare (zone and account ids in the Cloudflare dashboard).

**Auth:** `wrangler login` (OAuth) grants `pages:write` + `zone:read` but **NOT DNS write** — DNS record CRUD needs a separate API token (Zone:DNS:Edit + Zone:Read); wrangler's OAuth token also can't read DNS records (returns "Authentication error"). Pull the OAuth token from `~/.config/.wrangler/config/default.toml` (`oauth_token`) for raw Pages/Workers API calls.

**Per-site playbook** (one Pages project per site):
1. Get the built content. Private-repo tarball download is the trap: `gh api .../tarball/gh-pages` and `curl` to codeload both 404 (codeload drops/refuses the token). **Working method = git fetch into a fresh dir:** `git init /tmp/x; git -C /tmp/x remote add origin https://x-access-token:$(gh auth token)@github.com/ConductionNL/<repo>.git; git -C /tmp/x fetch --depth 1 origin gh-pages; git -C /tmp/x archive FETCH_HEAD | tar -x -C dest`. (`gh repo clone` fails — git-remote-https helper missing in this env.)
2. `npx wrangler pages project create <name> --production-branch main` then `wrangler pages deploy <dir> --project-name <name> --branch main --commit-dirty=true`.
3. Attach domain: `POST /accounts/{acc}/pages/projects/{name}/domains {"name":"<fqdn>"}` (Pages doesn't auto-create DNS if a conflicting record exists).
4. Repoint DNS: `PATCH /zones/{zone}/dns_records/{id}` to `{type:CNAME, content:"<name>.pages.dev", proxied:true}`. **Touch ONLY the GitHub-Pages CNAME — never the apex MX/TXT (Google Mail + verifications live on the apex name).**

**Gotchas:**
- **Cloudflare Pages cap = 20 projects per account.** Overflow sites → deploy as **Workers with static assets** (separate ~100 limit, no Pages slot): wrangler.jsonc `{name, compatibility_date, assets:{directory}}` + `wrangler deploy`; then attach domain via `PUT /accounts/{acc}/workers/domains {zone_id,hostname,service,environment:"production"}` (delete the conflicting CNAME first). identity + openwoo went this route.
- Build sites that have no `gh-pages` (workflow-built Pages) **locally with Node 20** (Node 22 breaks docusaurus 3.10: "Cannot convert undefined or null to object"). `identity.conduction.nl`=`design-system` (build = `npm install && npm run build:kit`, then stage `_site` = `preview/` as root + `brand/` + `diagrams/dist/` + `docusaurus-preset/{static,src}` + `tokens.css`/`typography.css`, per its `pages.yml`). `openwoo.conduction.nl`=`openwoo-app-website` (no lockfile → `npm install` not `npm ci`, then `docusaurus build`).
- Run deploys SERIALLY — concurrent wrangler deploys + npm builds caused intermittent "Project not found"/auth errors mid-fan-out.
- Vanity domains academy/commonground/connext are built INTO conduction-website (subpaths) — attach them to that one project, no separate build.
- `wrangler pages project list` is reliable; the REST list endpoint is finicky (per_page>~25 → 400).

**Revert (temporary failover — do when GitHub recovers):** `~/conduction-cf-failover/revert-to-github.sh` restores every record from the snapshot `cf-dns-full-export.json` (grey-cloud → conductionnl.github.io) and detaches the 2 Workers domains. Also re-bind conduction.nl's own Pages cname (`gh api -X PUT repos/ConductionNL/conduction-website/pages -f cname=www.conduction.nl`). Artifacts persisted in `~/conduction-cf-failover/`.
