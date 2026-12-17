---
name: conduction-website-deploy-and-preset
description: "How conduction.nl actually deploys (Cloudflare Pages, manual wrangler) + the docusaurus-preset publish flow and its unpublished-component gotcha"
metadata:
  node_type: memory
  type: reference
  originSessionId: 57579ba7-dfdf-4969-906d-8f10aafbd07d
  hub: ops-incidents
  visibility: public
---

**conduction.nl is a Cloudflare PAGES project**, NOT the `conduction-website-docs` Worker the Codeberg CI (`documentation.yml`) targets. Project `conduction-website` (direct-upload, source:None, prod branch `main`); domains conduction.nl + www + academy.conduction.nl + connext.conduction.nl + commonground.conduction.nl. Deploy a green build straight to prod, bypassing the (often-jammed) Codeberg runner:

```
cd conduction-website && npm run build   # outputs ./build
CLOUDFLARE_ACCOUNT_ID=<conduction-cf-account-id> \
  npx -y wrangler@latest pages deploy ./build --project-name=conduction-website --branch=main --commit-dirty=true
```

wrangler here is OAuth-authed as ruben@conduction.nl (token perms incl workers+pages write); npm is NOT logged in (no manual `npm publish`). Extract the OAuth token for CF API calls: `~/.config/.wrangler/config/default.toml` → `oauth_token`. CF account = Conduction's (id in the private repo). The standalone `conduction-website-docs` Worker has no custom domain (workers.dev only) — deploying there does NOT update conduction.nl.

**The docs build was red since 2026-06-15**: `connext.mdx` + `apps-catalog.js` import `AppGlyph` from `@conduction/docusaurus-preset`, but AppGlyph exists only on the preset's dev branch — **no published version (3.22.0 / 3.22.1-beta.1) has it** → undefined component crashes `/connext` static render → whole Docusaurus build fails (one bad page fails all). Fixed with a LOCAL AppGlyph shim in conduction-website (`src/components/AppGlyph`, token-painted monogram); drop it once the preset ships AppGlyph stable. **Build cache gotcha**: clearing `.docusaurus` is not enough — `node_modules/.cache` (webpack, ~380M) serves stale swizzle bundles; `rm -rf node_modules/.cache .docusaurus build` for a true clean build.

**Preset = `@conduction/docusaurus-preset`** lives in the `design-system` monorepo under `docusaurus-preset/`; publishes to npm via Codeberg `.forgejo/workflows/release-npm.yml` (semantic-release-monorepo, working-dir `docusaurus-preset`, on push to `main`). Repo package.json version is a placeholder (0.1.1); real version comes from semrel tags. So preset changes reach the fleet only after merge-to-main + that CI runs (gated on the runner).

Added 2026-06-16: **fleet-wide tutorial SeriesNav** (`feat/blog-series-nav` branch) — `SeriesNav` + `BlogSeriesNav` components, a `blog-series` plugin (groups posts by `series`+`partNumber` frontmatter → global data, all locales), a `theme/BlogPostItem/Footer` swizzle (reconstructs the footer — must NOT wrap `@theme-original` inside a preset theme, it recurses to a stack overflow), and auto-wiring in `createConfig`. Sites with a custom BlogPostPage that bypass BlogPostItem (the academy does) render `<BlogSeriesNav/>` directly. Live on conduction.nl for all 6 academy series. Nuance: the counter is ordinal position, so a series with a `Part 0` (build-an-app) shows its "Part 1: Scaffold" post as "Part 2 of 9".
