---
name: mijn-portals-worker-serves-portals-on-their-own-host
description: mijn.conduction.nl and mijn.commonground.nu are served since 18 Dec 2026 by Cloudflare Worker mijn-portals proxying to cloud.conduction.nl (AIO answers one domain); same-zone Worker fetches break on Flexible SSL unless a page rule sets cloud.conduction.nl/* to SSL strict
metadata:
  node_type: memory
  type: reference
  hub: ops-incidents
  visibility: public
  originSessionId: b6a16626-5f87-459f-9f82-22ed7c747339
  modified: 2026-12-18T07:41:10.765Z
---

Since 18 Dec 2026 the portaliq portals run on their own hosts through the Cloudflare Worker **`mijn-portals`** (local repo `~/conduction-cf-mijn-portals`, README + `rollback.sh` + `backup/` of the removed 302 page rules). cloud.conduction.nl is Nextcloud AIO, which answers to ONE domain, so the Worker fetches `https://cloud.conduction.nl<path>` (the instance always sees its own host) and rewrites absolute portal addresses in `Location` and text bodies (also the `\/` JSON form) back to the portal host. Only portal paths go through (`/`, `/apps/portaliq/`, `/custom_apps/portaliq|thematiq/`, theming, and `/login` + `/csrftoken` only as page fetches/posts for the in-page sign-in); everything else gets a 302 to cloud. Test hosts `test-mijn.conduction.nl` / `test-mijn.commonground.nu` are proxied CNAMEs on the same Worker.

🔴 **A Worker on zone conduction.nl fetching cloud.conduction.nl got a 301 from Cloudflare itself** (`server: cloudflare`, Location = same URL, even for https), because the zone is on **Flexible** SSL. The same fetch from the commonground.nu zone got a 200. A page rule on the *incoming* host (`test-mijn.conduction.nl/*` SSL strict) did NOT help; a page rule on the *fetched* host **`cloud.conduction.nl/*` with SSL Full (strict)** did. Direct visitors to cloud are unaffected (the record is DNS-only). 🔑 Diagnose same-zone Worker fetches with a probe path that returns status, Location and Server of the subrequest.

Limits: the instance sees Cloudflare's IPs for portal traffic (brute-force counting is shared); a successful client sign-in through the Worker was not verified on 18 Dec (no client account on cloud). The `~/.cloudflare-dns-token` can edit DNS, page rules and dynamic redirects, NOT configuration or origin rules; wrangler's OAuth login deploys Workers and routes. See [[environments-programme]], [[portaliq-resident-session-is-per-origin-so-one-host-serves-the-portal]], [[identity-conduction-cloudflare-worker-deploy]].
