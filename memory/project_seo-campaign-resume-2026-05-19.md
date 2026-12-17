---
name: seo-campaign-resume-2026-05-19
description: "SEO campaign progress as of 2026-05-19 evening. Easy-picks (#80,"
metadata:
  node_type: memory
  type: project
  originSessionId: 9f3ddd22-0fd9-4706-a71a-d1c2d2e11d2e
  hub: hub_business
  visibility: public
---

End-of-day checkpoint 2026-05-19. All three SEO easy-picks shipped and verified live.

## What's done

- AI-crawler baseline live on all 17 fleet docs sites + conduction.nl (robots.txt, llms.txt, JSON-LD, og-image, sitemap with lastmod, validator gate).
- SEO baseline live on the same 18 properties (sitemap lastmod, legal-link fix, social-card defaults, title dedup on conduction.nl marketing pages).
- Preset 3.8.0 shipped BreadcrumbList via `<DetailHero>`, TechArticle via DocItem/Content swizzle, IndexNow postBuild plugin.
- Preset 3.9.0 added the TechArticle hard-fail gate in `validate-ai-baseline`. Round-6 fleet sweep landed on all 18 properties.
- **#80 per-app docs title format fix — DONE.** 18/18 docs sites have descriptive `<Layout title>` props paired with the auto-appended brand suffix. ~33 PRs.
- **#81 meta descriptions slice — DONE.** 18/18 sites have hand-written descriptions on homepage + intro + (where applicable) installation pages. ~36 PRs.
- **#79 Core Web Vitals — DONE.** Preset 3.10.0 ships `useLazyStylesheet` and moves all 5 decorative stylesheets (canal-footer, kade-cyclist, hex-rain, logo-memory, platform-diagram) off the render-blocking path. Round-7 fleet sweep adopted 3.10.0 on all 18 properties. Verified live: decidesk.conduction.nl has zero `rel=stylesheet` /lib/*.css tags in `<head>` post-deploy.
- SEO epic + 7 child issues filed on ConductionNL/.github: #74 (Search Console tokens, pre-existing), #75 (epic), #76 (IndexNow keys), #77 (/nl/ translation), #78 (apex pillar hub), #79 (CWV DONE), #80 (titles DONE), #81 (meta descriptions DONE), #82 (E-E-A-T author pages).

## What's NOT done (need user input — Claude can't ship these)

Open epic children in #75:
- **#74 GSC DONE 2026-05-19 evening** — user set up domain property for conduction.nl via DNS TXT. Covers all 18 properties automatically. Bing Webmaster side still open (rolls into #76).
- **#76** Bing Webmaster + IndexNow keys — need user to register at bing.com/webmaster and bing.com/indexnow.
- **#77 NL translation: conduction-website fully bilingual 2026-05-19 evening** — 27 conduction-website pages now have correct EN+NL pairs across 7 PRs (#65-#71). Wave 1 (5 apps + 9 sidecars + contact + orphan delete in #65-#67). Wave 2 (10 EN-native academy posts translated to NL in #68-#70). Wave 3 (3 NL-native academy posts flipped: Dutch original moved to i18n/nl/, fresh EN translation written at canonical /academy/<slug>/ in #71). The conduction.nl marketing surface that was triggering duplicate-canonical warnings is now genuinely bilingual. Outstanding: editorial review of the AI translations (agents flagged tone choices worth spot-checking — see PR descriptions per wave). Plus the per-app docs sites' /nl/ trees (17 sites × ~30 pages each) are still EN-fallback — substantial future work.

## GSC 404 cleanup shipped 2026-05-19 evening (separate from #77)

- conduction-website #64: new /contact page (was 404 — business-critical) + 3 redirects (/over-ons → /about/, /openconnector → openconnector.conduction.nl, /openconnector/support → openconnector subdomain support).
- docudesk #209 + #210: 4 cross-domain redirects for legacy /iso, /privacy, /terms, /nl/terms → www.conduction.nl/{iso,privacy,terms}.
- ~30 remaining 404s have no current equivalent (componenten/* legacy WP catalog, old training pages, sample-page, etc.) — let them fade naturally over 1-3 months.
- **#77** /nl/ docs translation — needs human translation pass per site.
- **#78** Apex pillar hub content — needs decision + copy from user.
- **#82** Author / E-E-A-T pages — needs author bios + photos from team.

## Quirks (see [[fleet-docs-branch-quirks]])

- openregister: NO `development` branch; target `documentation` directly.
- nextcloud-app-template: NO `documentation` branch; deploys from `development`.
- zaakafhandelapp: docs/ only on `documentation` branch; bump directly there.
- planix + deskdesk: had stale preset carets pinning below 3.x; round-7 widened both to ^3.10.0.
- larpingapp: canonical is `ConductionNL/LarpingNextApp`.
- conduction-website: root-level package-lock.json (no docs/ subdir); deploys from development.
- `.npmrc` blocks fresh @conduction/* releases under 24h cooldown; override per-install with `--min-release-age=0`.

## Field-data verification (delayed gates)

Core Web Vitals field data (CrUX p75) takes ~28 days to stabilize after deploy. After 2026-06-16, re-check PageSpeed Insights field data for www.conduction.nl and a sample of fleet sites to confirm LCP < 2.5s at p75. Until then the #79 implementation gate is met but the metric gate is pending.

## On resume

Wait for user to provide #74 / #76 tokens. The /nl/ translation and apex pillar hub work needs human authorship — not Claude-shipable. The author pages need real headshots and bios.
