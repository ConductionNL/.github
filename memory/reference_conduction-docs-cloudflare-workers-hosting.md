---
name: conduction-docs-cloudflare-workers-hosting
description: "procest.conduction.nl docs are hosted as a Cloudflare Worker (static assets), not GitHub Pages/Pages; how to publish + which token works"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15b595d0-3837-44b8-89bc-c108fde8bb25
  hub: ops-incidents
  visibility: public
---

`procest.conduction.nl` docs are served by a **Cloudflare Worker** named `procest-docs` (Workers Static Assets), with the hostname bound as a **Workers Custom Domain**. NOT GitHub Pages, NOT a Pages project. The zone DNS shows a read-only, worker-managed `AAAA 100:: (proxied)` record for the hostname — you cannot PATCH/PUT it (API code 1043 "read only"); the Worker owns it. Attaching the hostname to a Pages project stays stuck at `pending` ("CNAME record not set") because the Worker custom domain already owns the name — don't go the Pages route.

**To publish the docs site** (from `apps-extra/procest/docs`):
1. `npx docusaurus build` → outputs `build/` (onBrokenLinks=warn, so nl-locale broken-link warnings are non-fatal; an unescaped `{expr}` in a `.md` file IS fatal — MDX parses `.md` too, wrap in backticks).
2. A minimal `wrangler.jsonc` is needed (repo has none tracked): `{ "name": "procest-docs", "compatibility_date": "2025-06-01", "assets": { "directory": "./build", "not_found_handling": "404-page" } }`.
3. `wrangler deploy` — diffs against existing assets, keeps the `procest.conduction.nl` custom-domain binding. No DNS change required.

**Tokens** (verify with `/user/tokens/verify`): `~/.cloudflare-dns-token` is the VALID DNS-edit token. `~/.cf-dns-token` (used by [[conduction-cloudflare-pages-failover]] failover.sh) is EXPIRED — "Invalid API Token". The wrangler OAuth token (`~/.config/.wrangler/config/default.toml`) can do Workers + Pages but not zone DNS edits. Account: Conduction `<cloudflare account id>`; zone conduction.nl `<cloudflare zone id>`.

The fleet "docs deploy from `documentation` branch" note ([[docs-deploy-documentation-branch]]) describes the source branch CI builds from; the actual procest hosting is this Worker. Other fleet docs sites may similarly be Workers — check `workers/domains?zone_id=` for the hostname before assuming GitHub Pages.
