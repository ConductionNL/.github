---
name: preset-4.0-wrap-user-presets
description: Open follow-up for @conduction/docusaurus-preset 4.0 — wrap user-supplied presets array to inject DEFAULT_SITEMAP_OPTIONS automatically (currently sites that pass their own presets miss the sitemap lastmod default).
metadata:
  node_type: memory
  type: project
  originSessionId: 9f3ddd22-0fd9-4706-a71a-d1c2d2e11d2e
  hub: hub_programmes
  visibility: public
---

Preset 3.6.0 added `DEFAULT_SITEMAP_OPTIONS` (lastmod from git mtime, drops priority/changefreq per Google 2026 guidance). The constant is only consumed when `opts.presets` is absent in `createConfig()` — but every consuming site (conduction-website + all 17 fleet docs sites) passes its own `presets:` array to override docs/blog options, so the preset's sitemap default never applies.

Net effect today: even with preset 3.6.2 installed, fleet sitemaps still ship without `<lastmod>`. The validator was forced to warn-only because hard-failing on lastmod blocked deploys fleet-wide. Google's only sitemap-level freshness signal is therefore not being sent.

**Why:** the preset's job is to be unobtrusive. `createConfig` returns a Docusaurus config object, sites mutate or pass overrides, and the preset honours whatever the site wants. That's the right design for explicit overrides; it just doesn't compose well for default config that needs to land inside a nested config tree.

**How to apply:** preset 4.0 wraps `opts.presets`. When the user passes a `['classic', config]` entry, the wrapper walks `config`, and for keys the site hasn't set (or set to null), it injects the preset default. For sitemap specifically: if `config.sitemap` is undefined, inject `DEFAULT_SITEMAP_OPTIONS`; if it's `null`, leave it null (explicit opt-out); if it's an object, deep-merge with DEFAULT_SITEMAP_OPTIONS taking lower precedence. After the wrap is in place, the validator's lastmod check can flip back to hard-fail.

Scope: preset major bump (breaking-change-shaped: sites that intentionally shipped no sitemap config would suddenly get one). Fleet adoption is a follow-up sweep. Pair with a wrapped `themeConfig` injection too for the same DEFAULT_METADATA / image-image-defaults pattern (which today only applies when opts.themeConfig is undefined; sites pass their own).

Tracked here so future-me doesn't re-litigate why the SEO lastmod work didn't actually land in the fleet despite the preset shipping the constant. Related: [[app-served-paths]] (other places where the preset's defaults don't compose), [[journeydoc-rollout]].
