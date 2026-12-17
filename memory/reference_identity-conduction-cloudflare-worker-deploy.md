---
name: identity-conduction-cloudflare-worker-deploy
description: "How identity.conduction.nl (design-system brand kit) is built and deployed — Cloudflare Worker, not GitHub Pages; since 8 Dec 2026 deployed by GitHub Actions identity-worker.yml on every push to main"
metadata:
  node_type: memory
  type: reference
  originSessionId: bd4bea34-9e59-453d-94de-95ce48be29a8
  hub: ops-incidents
  modified: 2026-10-17T08:11:34.850Z
  visibility: public
---

**UPDATE 2026-12-08 (Ruben approved): deployed from the cloud.** design-system `.github/workflows/identity-worker.yml` runs on every push to `main` and on `workflow_dispatch`: `node scripts/stage-site.mjs`, drop files >25 MiB, then `wrangler versions upload` + `versions deploy <id>@100%` with repo secrets `CF_API_TOKEN`/`CF_ACCOUNT_ID`, then checks /movies/ is 200 (#1450-#1452; first green run 48039191437).
- 🔴 `wrangler deploy` FAILS with the repo token: it reconciles the zone route (`/zones/.../workers/routes`), which that token may not edit. `versions upload/deploy` leaves the existing route alone.
- 🔴 No `npm install`: stage-site and kit-zip use only `node:` built-ins; installing pulled the Docusaurus tree and broke on a half-published `@algolia/autocomplete-shared` (metadata up, tarball 404).
- 🔴 A merge commit with `[skip ci]` does NOT trigger it; dispatch by hand (`gh workflow run identity-worker.yml -R ConductionNL/design-system --ref main`) or merge without `[skip ci]`.
- 🔴 identity answers a HEAD WITHOUT Content-Length (and ignores Range): read sizes with `curl -s -D - -o /dev/null --max-time 4 <url>`. The workflow's step 'Check every movie is served as deployed' does this for demo-*.mp4 (#1454/#1455; first green 48070607281, 14/14 ok). The cloud sandbox cannot reach identity.conduction.nl, so cloud lanes read that step instead.
- Local `npx wrangler@4 deploy` from a `main` checkout still works as a fallback.

identity.conduction.nl (the Conduction design-system brand kit) is now served by a **Cloudflare Worker** named `identity-conduction` (the Conduction Cloudflare account), NOT GitHub Pages.

**Why the switch (2026-06-16):** canonical repo migrated to Codeberg (`codeberg.org/Conduction/design-system`, `origin`). The old GitHub `ConductionNL/design-system` is **archived** (frozen ~2026-05-29) but its GitHub Pages was still serving identity.conduction.nl (stale) behind Cloudflare. No CI bridged Codeberg→live.

**Mechanism:** Worker serves static assets from `_site/`; attached via a **zone route** `identity.conduction.nl/*` (zone conduction.nl) in `wrangler.jsonc`. Route runs in front of the existing proxied DNS record, so **no DNS change needed** — which matters because the local wrangler OAuth token has `zone (read)` only (no DNS write), so a Cloudflare **Pages custom domain was NOT possible**. The other product pages (conduction.nl/connext/academy/commonground/www) are a separate Pages project `conduction-website`.

**Deploy:** `npm run deploy` = `node scripts/stage-site.mjs && wrangler deploy`. stage-site.mjs rebuilds `_site` from preview/ + brand/ + diagrams/dist + docusaurus-preset/{static,src} + tokens.css/typography.css (same layering the old pages.yml used; serving only ever used static+src of docusaurus-preset). `_site/` is now gitignored (was a stale hand-committed 624-file snapshot, untracked 2026-06-16).

**Codeberg CI:** `.woodpecker.yml` runs the same steps on push to main but is **dormant** — needs the repo enabled in Woodpecker (ci.codeberg.org) + secret `cloudflare_api_token` (scopes: Account Workers Scripts:Edit, Zone Workers Routes:Edit + Zone:Read on conduction.nl). User finds Codeberg CI slow, prefers manual `npm run deploy`.

Codeberg push is flaky (HTTP 400/504) — set `http.postBuffer 524288000`, retry 2-5×. See [[feature/web-push or fleet notes on Codeberg flakiness]].

**Addendum 2026-10-08 (screens deploy):** (1) wrangler's OAuth login expires and cannot refresh non-interactively ("Not logged in. Your auth token has expired"); Ruben runs `npx wrangler login` in his own terminal, after which `npx wrangler deploy` works from a session. (2) Workers static assets refuse any file over 25 MiB: `brand/assets/films/connext-film-1080p.mp4` (35.5 MiB, from PR #95) blocks every deploy; I removed it from `_site/` by hand before deploying. **How to apply:** make `stage-site.mjs` skip files over 25 MiB (or host the film elsewhere) before the next deploy, otherwise `npm run deploy` fails again. Clean URLs: the Worker 307s `x.html` to `/x`, so curl checks must follow redirects.

**Addendum 2026-10-17 (screens build status):** the GitHub repo `ConductionNL/design-system` is live again and its `pages.yml` still runs green on every push to main, deploying to GitHub Pages. But that is NOT what identity.conduction.nl serves: the domain stays on the Worker. Screens round 12 merged 14 status refreshes (design-system #243 to #256), and Ruben saw none of them on /screens, because nothing ran `wrangler deploy`. **How to check:** curl a file that is new on main (e.g. `/screens/build-status.json`). A 404, or responses without `last-modified`/`etag` headers (GitHub Pages always sends them), means the Worker still serves an old `_site`. A green Pages run proves nothing about the live site. `stage-site.mjs` prints "Left out" for the 35 MiB film but leaves an old copy in `_site/` from earlier staging, so delete `_site/brand/assets/films/connext-film-1080p.mp4` before `wrangler deploy`. Related: [[the-instrument-answers-about-something-adjacent]].

- 2026-10-19 harvest (session d952d9bc, 10-08/09): the auto-mode classifier blocks `npm run deploy` / `wrangler deploy` of identity.conduction.nl unless Ruben approved THAT deploy; his "je hebt toestemming voor live zetten" covered one deploy, and the next one (PR #142, browser sound mixes) was blocked again. Ask per deploy, or Ruben deploys himself from a main checkout: `node scripts/stage-site.mjs && npx wrangler deploy`. A deploy publishes ALL of main, including other sessions' merged-but-not-live PRs.

- 2026-11-09 harvest (session 2d3e1a2d, 26-27 Oct): the full manual deploy from a fresh `main` clone mirrors CI: `npm install`, `npm run build:kit`, `node scripts/stage-site.mjs`, `npx wrangler deploy`, then `git checkout -- preview/components/` (build:kit regenerates four component pages that must not be committed). Before staging, check `diagrams/dist` exists in the clone; if staging skips a missing source, the deploy can drop /diagrams/ from the live site. Merging to main alone changed nothing live on 26 Oct (#591): only the wrangler deploy did.

- 17-19 Oct 2026 (session e7f5038b): Cloudflare answers 403 to Python's default user agent (urllib) on identity.conduction.nl; that is a bot block, not the site. Check the live site with curl (or set a browser User-Agent). Ruben chose "Keep the Worker" over a GitHub Pages switch. The screens lanes deploy from `~/memcap-work/screens/round6/DS-STATUS/design-system` at origin/main with `node scripts/stage-site.mjs && find _site -size +25M -delete && npx -y wrangler@4.151.1 deploy`; `tools/publish-status.sh` exits early when build-status has not changed, so after merging other PRs deploy by hand with that command.

- 2026-11-29 (partner logos, design-system #1229): `diagrams/dist` no longer exists on main and that is fine: diagrams moved to `preview/diagrams/` and are staged with preview/, so /diagrams/ stays live without it. The 26 Oct "check diagrams/dist exists" step is obsolete; check `_site/diagrams` has files after staging instead. Sequence that worked from a fresh clone: `npm install`, `npm run build:kit`, `node scripts/stage-site.mjs`, `find _site -size +25M -delete`, `npx -y wrangler@4.151.1 deploy`, `git checkout -- preview/components/`. Merge alone again changed nothing live; "put this all live" from Ruben covered the deploy.

**3 Dec 2026 (coordinator, Ruben asked):** redeployed from the laptop in ~2 min, no CI: fresh `git clone --depth 1` of design-system main, `node scripts/stage-site.mjs` (stages `_site/`, ~366 MB, leaves out files over 25 MiB), then `npx -y wrangler@4 deploy` (the repo does not install wrangler, so `npm run deploy` fails without it). The laptop's wrangler OAuth login (ruben@conduction.nl, account Conduction <cloudflare account id>) refreshed itself although its access token had expired, so check with `npx -y wrangler@4 whoami` first. Verify by comparing the board count in `https://identity.conduction.nl/screens/screens.json` before and after (1679 -> 1693). Cloud lanes cannot do this (no Cloudflare login); they queue REDEPLOY PLEASE and the coordinator runs it.
