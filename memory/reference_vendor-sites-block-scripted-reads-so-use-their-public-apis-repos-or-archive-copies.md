---
name: vendor-sites-block-scripted-reads-so-use-their-public-apis-repos-or-archive-copies
description: "Many competitor and docs sites refuse curl or WebFetch from the dev box or rate-limit bursts; known per-site workarounds (public APIs, docs repos, llms.txt, archive copies) as of Sep 2026"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-research-and-reasoning
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

Parity wave 5, 26 Sep 2026:
- A burst of 8 parallel fetches to the Pipedrive KB got a Cloudflare 429 with an hour retry-after that also covered WebFetch and browser-3; 141 articles were read from web.archive.org copies (max about 20 per burst), each cell naming the snapshot date and canonical URL.
- Personio help centre pages 403, but the public Zendesk help-centre API returned all 629 articles. help.sap.com (LeanIX) served JSON endpoints. Mendix/Power Apps: shallow-clone the public docs repos. MuleSoft: anonymous Exchange API. Jira: public REST on jira.atlassian.com.
- nextcloud.com refuses this box from shell and WebFetch. docs.moodle.org 403s curl, WebFetch works. totara.help: use `llms.txt` then WebFetch. learn.microsoft.com 429s under load: read MicrosoftDocs GitHub sources. 1Password answers curl with a browser UA. hr2day.maglr.com: read `data.maglr.com/1697/issues/<issue>/<spread>/index.html`.
- Always blocked: G2, Capterra, getapp, Gartner, TrustRadius, community.visma.com, helpdesk.loket.nl; wiki.decos.com is login-only.
- PeerSpot answers 200 for pages that are not the product: a status code alone does not confirm a source.

**How to apply:** fetch sequentially, try API/docs-repo/archive routes before the browser, record the route in `readHow`, one reader per shared browser.
