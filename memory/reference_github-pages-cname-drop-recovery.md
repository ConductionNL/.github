---
name: github-pages-cname-drop-recovery
description: "GitHub Pages incidents can silently drop a repo's custom-domain binding (site 404s everywhere); how to diagnose, rebind, and the GHCR fallback image."
metadata:
  node_type: memory
  type: reference
  originSessionId: c4138105-dac0-40db-b708-c638eddd21a9
  hub: ops-incidents
  visibility: public
---

A GitHub Pages incident can **silently drop a repo's custom-domain binding**, taking the live site fully down even though everything looks healthy. Seen on conduction.nl 2026-05-26.

**Symptoms**
- Every path 404s, including `/` and `/index.html`.
- The served 404 is **GitHub's generic ~9 KB page** (content-length ~9115), NOT the site's own custom `404.html` (e.g. conduction's was 31 KB). Comparing sizes confirms GitHub isn't serving from the branch at all.
- DNS is correct (points at GitHub Pages IPs), `gh-pages` content is intact (`index.html`, `CNAME`, `.nojekyll`), and deploy/`pages/builds` records all show success.
- The tell: `gh api repos/<owner>/<repo>/pages -q .cname` returns **empty/null** though it was previously set to the domain.

**Fix** — re-set the custom domain, then force a build:
```
gh api -X PUT  repos/<owner>/<repo>/pages -f cname=<domain>
gh api -X POST repos/<owner>/<repo>/pages/builds
```
During the **incident tail this PUT returns 400 `"You cannot set a custom domain at this time"`** even when githubstatus.com shows all components green (and `workflow_dispatch` may 500). The status page lags reality. You must wait for GitHub to unlock the domain API, then retry the PUT — a content redeploy alone never fixes it. A retry loop (PUT every ~90s) re-binds the instant GitHub recovers.

**Portable fallback (so the site can be served off Pages during an outage)**
The centralized `documentation.yml` (ConductionNL/.github, PR #104, merged 2026-05-26) now builds + pushes an Apache image of every site to GHCR on each deploy — covers conduction-website, docs.conduction.nl, and all product pages (`@main`, no per-repo change). Run anywhere:
```
docker run --rm -p 8080:80 ghcr.io/conductionnl/<repo>:latest   # e.g. conduction-website
```
Building the image **locally**: use **Node 20** (nvm). Node 22 fails the Docusaurus 3.10 build with `TypeError: Cannot convert undefined or null to object` in route generation. Dockerfile = `httpd:2.4-alpine` + `COPY build/` + `ErrorDocument 404 /404.html`. GHCR **package visibility is UI-only** (no REST endpoint; PATCH returns 404) — flip to public at `github.com/orgs/ConductionNL/packages/container/<pkg>/settings`.

Related: [[fleet-docs-branch-quirks]], [[docusaurus-preset-fleet-v3]].
