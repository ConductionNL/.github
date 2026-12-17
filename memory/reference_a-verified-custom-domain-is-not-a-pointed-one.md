---
name: a-verified-custom-domain-is-not-a-pointed-one
description: "docs.conduction.nl is a Cloudflare WORKER (Static Assets), not GitHub Pages — every *.conduction.nl docs site is. GitHub Pages reported the domain as its own, verified, while serving nobody. Find what BINDS a hostname before theorising about DNS or cache."
metadata:
  node_type: memory
  type: reference
  originSessionId: 17a86670-4545-47de-87b5-848b0839d1de
  modified: 2026-08-17T20:46:51.456Z
  hub: evergreen-refs
  visibility: public
---

2026-08-17. Chased this through four wrong theories before measuring the right
thing. The resolution: **`/accounts/{id}/workers/domains` maps
`docs.conduction.nl -> conduction-docs`.** ~34 hostnames are bound that way
(`openregister-docs`, `shillinq-docs`, …) — the fleet pattern. `gh-pages` is
only where CI parks the build; the Worker is what the public hits.

🔑 **ENUMERATE WHAT BINDS THE HOSTNAME FIRST.** One call ends it:
`GET /accounts/{acc}/workers/domains?per_page=100`. I instead reasoned from
headers, bundle hashes and cache semantics for an hour. ⚠️ Worker **custom
domains do NOT appear in `zones/{id}/workers/routes`** — I checked routes, saw
only an unrelated entry, and wrongly excluded Workers.

🔴 **GITHUB PAGES CLAIMED A DOMAIN IT DOES NOT SERVE.** `cname:
docs.conduction.nl`, `protected_domain_state: verified`, CNAME file in
`gh-pages` — all true, all irrelevant. **Ownership config is not delivery.**
And `https_certificate.state: null` was the tell I misread as "pending" when it
meant "this domain was never actually pointed here".

🔴 **MY `--resolve` ORIGIN PROBE PROVED THE WRONG PROPOSITION.**
`curl --resolve docs.conduction.nl:80:185.199.108.153` returned 200 with current
content — I read that as "the origin is fine, so the CDN is stale". But GitHub
Pages routes by **Host header**, so that only proved *GitHub holds a build for
that name*, never that anything sends traffic there. **A host-header probe
answers "would X serve this?", not "does X serve this?"**

🔑 **STILL THE BEST CHEAP TEST — a path that never existed anywhere:**
origin 404 = 24,162 bytes (custom 404 page); public host 404 = **0 bytes**.
That correctly proved the public host answered alone. It just does not tell you
*who* the host is — pair it with the binding lookup.

🔴 **IT NEARLY CAUSED TWO HARMFUL FIXES.** First "purge the cache" (would have
dropped the only served copy). Then "repoint DNS to GitHub Pages" — which the
user approved on my recommendation, and which would have abandoned the fleet's
Worker architecture to route around a non-problem. **When a decision was taken
on your analysis and the analysis changes, reopen it.**

✅ **The actual fix, no DNS change:** download the CI build
(`gh api repos/O/R/tarball/gh-pages`), write
`name = "conduction-docs" / compatibility_date / [assets] directory = "./build"`,
`wrangler deploy`. Matches the retired Forgejo workflow at
`.forgejo/workflows/documentation-deploy.yml` — which is where the pattern was
documented all along, in the repo, unread.

⚠️ **THE PIPELINE IS STILL SPLIT**: GitHub Actions publishes to `gh-pages`;
nothing pushes to the Worker since Forgejo was retired. Without a `wrangler
deploy` step (needs `CF_API_TOKEN` + `CF_ACCOUNT_ID`; repo holds only
`ALGOLIA_*`), the site goes stale again on the next docs change.

⚠️ **wrangler's OAuth token ≠ an API token**: `pages`/`workers` write yes;
`dns_records`, `purge_cache`, zone settings, `user/tokens/verify` all return
`Authentication error`.

Related: [[a-workflow-that-never-started-is-not-a-failing-job]] ·
[[conduction-doc-sites-www-vs-docs]]

**3 Nov 2026:** the docs deploy (`deploy-docs.yml` → documentation.yml) builds fine but FAILS at publish: `CF_API_TOKEN` is empty in ConductionNL/.github, so the Worker publish is skipped and only gh-pages (which nothing reads) updates. Red since at least 29 Oct. Fix is a repo/org secret `CF_API_TOKEN` (Cloudflare token with Workers deploy rights) visible to ConductionNL/.github, then re-run deploy-docs.
