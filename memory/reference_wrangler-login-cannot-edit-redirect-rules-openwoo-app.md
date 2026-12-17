---
name: wrangler-login-cannot-edit-redirect-rules-openwoo-app
description: "The openwoo.app redirect to openwoo.conduction.nl is a dynamic Cloudflare redirect rule in the openwoo.app zone, not in any repo; wrangler login cannot read or edit redirect or page rules"
metadata:
  type: reference
  node_type: memory
  hub: ops-incidents
  harvested_from: 2e9417a0-6a44-460f-828f-2d4cab7f3ae5.md
  harvest_run: 2026-12-14-0900
  visibility: public
---

**Where it lives:** `openwoo.app` (and `www.`) redirects with a 301 from a rule in the Cloudflare zone openwoo.app, in the Conduction account. No ConductionNL repo holds it. Ruben changed it in the dashboard on 2026-12-01 from `https://www.conduction.nl/solutions/openwoo/` to `https://openwoo.conduction.nl/`.

**Current form:** type Dynamic, expression `concat("https://openwoo.conduction.nl", http.request.uri.path)`. Path and query string are kept (checked with curl the same day). A Static target sends every deep link to the homepage. With Dynamic, a path that does not exist on the target gives a 404.

**Access trap:** the OAuth token from `npx wrangler login` finds the zone, but reading its redirect rules or page rules fails with "Authentication error" / "Unauthorized". Logging in again does not help. Two ways that work:
- Ruben edits it himself in the dashboard: zone, Rules, Redirect Rules (older ones sit under Page Rules). This took a minute.
- A custom API token limited to that zone: Zone Read, Single Redirect Edit, Page Rules Edit. Not tried.

A Worker route on the same host is no workaround: Cloudflare runs redirect rules before Workers, so the old redirect keeps winning.

Related: [[conduction-cloudflare-pages-failover]] [[identity-conduction-cloudflare-worker-deploy]]
