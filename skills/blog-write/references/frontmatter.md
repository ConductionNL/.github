# Docusaurus blog frontmatter

Two output modes depending on the target site:

| Target | Extension | Components | Reason |
|---|---|---|---|
| Conduction docs sites (pipelinq, decidesk, conduction.nl, etc.) | `.mdx` | Full `@conduction/docusaurus-preset` | Sites bundle the preset; design-system components render |
| **rubenlinde.nl** | `.md` | Markdown + admonitions only | Personal blog without the Conduction preset |

A `.md` file in a Conduction site would render imported components as literal text. An `.mdx` file pushed to rubenlinde.nl would fail the build because the imports resolve to nothing. Pick the right extension for the target.

Externally we call them "blogs"; the internal taxonomy uses `contentType: opinion` for academy-style opinion pieces.

## File paths

### Conduction docs sites

```
<app>/docs-site/blog/YYYY-MM-DD-<slug>.mdx
```

Or, when the site uses the Academy structure:

```
<app>/docs-site/academy/YYYY-MM-DD-<slug>.mdx
```

- `<app>` — the target app's repo
- `docs-site/` — the Docusaurus site root inside the repo
- `blog/` or `academy/` — check what the target site uses. conduction.nl currently uses `academy/`.

### conduction.nl academy — the LIVE conventions (verified 2026-08-10)

The template below predates the current site. Before writing, open one recent academy post and copy its exact shape. What the live site actually does:

- **Directory per post**, not a flat file: `academy/YYYY-MM-DD-<slug>/index.mdx`. The date lives in the directory name.
- Frontmatter uses **`summary:`**, not `description:`. Also `contentType: opinion`, `durationMinutes: <n>` (your curated read time — the layout otherwise shows Docusaurus's inflated word-count estimate), and **capitalised** `tags:` (`[Opinion, Open source, Governance]`).
- Truncate marker is the MDX comment **`{/* truncate */}`**, NOT the HTML `<!--truncate-->` (the HTML form renders as literal text on this site).
- **No `<DetailHero>`.** The swizzled `BlogPostPage` builds the hero from frontmatter; an opinion post gets a FeaturedCard-style masthead automatically. A leftover `DetailHero` import that you never use will fail the linter/build.
- Opinion posts live at slug **`opinion/<title-slug>`** (title as slug, per the SKILL title rule). The `/academy/opinion/` index itself is a static stub redirecting to `/academy/?type=opinion`.
- End with a numbered, annotated **`## Sources`** section (see below), the same annotated shape as rubenlinde.nl footnotes but as a visible list, not `[^n]` footnotes.
- Posts naming apps in `apps: [...]` frontmatter: when the post has a `## Sources` section, also set **`appsCta: inline`** and mount `<AppCrossLinks>` just above the sources heading (SKILL Step 7 has the snippet) — otherwise the auto-appended app CTAs land *below* the sources. Every slug must exist in the preset's `APPS_REGISTRY` **and** `app-glyphs.json`; a registered app without a glyph renders an empty hexagon on its card.

### The `ai:` disclosure key (EU AI Act art. 50)

Sites on `@conduction/docusaurus-preset` ≥ 3.28.0 read an `ai:` frontmatter key and render a disclosure mark: `assisted` ("written with AI assistance"), `modified`, or `generated`. Default **`assisted`** for blog-write output. Absent key = silent; an unrecognised value warns at build and renders nothing. ⚠️ a site that swizzles its blog layout may bypass the preset wrapper entirely — verify the mark renders in the built HTML (`grep "AI assistance" build/.../index.html`), don't trust the key being present.

### rubenlinde.nl

```
blog/<category>/YYYY-MM-DD-<slug>.md
```

Categories:
- `personal/` — Personal posts, developer tutorials, tech experiments. Informal voice.
- `platform-ai-en-overheid/` — AI & Government policy. Semi-formal, accessible, educational.
- `conduction/` — Digital sovereignty, open source, EU policy. Professional, opinionated. The Foreign-Tech / lock-in / NIH register.

### Common

- `YYYY-MM-DD` — today's date. Docusaurus uses this for the post date if no `date:` is in the frontmatter.
- `<slug>` — short, kebab-case, ASCII only. Six words max.

## Frontmatter template

```yaml
---
slug: nextcloud-is-your-platform
title: Nextcloud is your platform. You just refuse to see it.
authors:
  - ruben
tags:
  - opinion
  - open-source
  - sovereignty
  - nextcloud
image: /img/blog/nextcloud-platform.png
description: Every European sovereign-workplace project lists Nextcloud as cloud storage. That framing will cost you in year three.
contentType: opinion
---
```

## Field rules

- **slug**: kebab-case, ASCII, recognisable a year from now.
- **title**: the **provocative thesis**, not a clever headline and not a neutral topic label. A good title makes a technically literate reader want to argue with it before they click. Two tests: (1) does the title state a claim, not a category? (*"Nextcloud is your platform, you just refuse to see it"* ✓; *"On Nextcloud as a platform"* ✗); (2) would a vendor's marketing department refuse to publish this title? If yes, you're close. Title and opening sentence are a matched pair, not a hierarchy.
- **authors**: a list. Default to `ruben`. The author IDs map to entries in the site's `authors.yml`; if Ruben isn't yet registered, add him with name, title (Founder, Conduction), and avatar before publishing.
- **tags**: 2–5 tags, lowercase, kebab-case. Reuse existing tags. Always include `opinion`. Common tags: `open-source`, `lock-in`, `sovereignty`, `common-ground`, `nih`, `eurostack`, `ai`, `mkb`, `geopolitics`.
- **image**: optional, recommended. Path relative to the site's `static/` folder.
- **description**: one sentence, max ~160 characters. Shows up in post list, SEO meta, social cards. Sharp — second hook after the title.
- **contentType**: always `opinion` for blog-write output. Externally still called "blog".
- **summary vs description**: the field name differs per site. conduction.nl academy uses **`summary:`**; the template above shows `description:`. Match the target's live posts.
- **ai**: `assisted` by default for co-written posts (see the disclosure section above).
- **durationMinutes**: set your own honest read time; do not rely on the auto-estimate, which counts the source list.

## After the frontmatter

### `.mdx` (Conduction sites)

```mdx
import { DetailHero, PullQuote, Outcomes, Outcome } from '@conduction/docusaurus-preset/components';
```

Only import what the post uses. See [design-system.md](design-system.md).

### `.md` (rubenlinde.nl)

No imports. Standard Markdown only. Use admonitions for callouts:

```markdown
:::tip
Begin met één werkproces. Niet vijftien.
:::

:::warning
Denken dat de migratie technisch is. Het is organisatorisch.
:::
```

## The `<!--truncate-->` boundary

Docusaurus uses a truncate marker to mark where the blog excerpt ends. Place it after the opening paragraph (or two). Everything before is the teaser; everything after is the full body. **Use `<!--truncate-->` in `.md` files (rubenlinde.nl) and the MDX comment `{/* truncate */}` in `.mdx` files (conduction.nl academy)** — the HTML comment renders as literal text inside MDX.

```markdown
Nextcloud is your platform. You just refuse to see it.

I have been sitting through a lot of sovereign-workspace presentations
lately, and they all do the same thing.

<!--truncate-->

## Suite, workspace, platform
...
```

Without the truncate marker, the entire post renders on the index page. Always include it.

## Footnote format

Posts that cite reports, dashboards, news incidents, or specific data use footnoted references. Conduction convention (period-separated, no em-dashes):

```markdown
[^1]: **Source Name**. [Link Title](https://url). Description of what this source is and why it's relevant.
```

Real example:

```markdown
[^1]: **Collabora Office**. [Collabora Online](https://www.collaboraonline.com/). Open-source office suite based on LibreOffice, deployed across European governments.

[^2]: **iBestuur survey 2025**. [Only 9% consider migration feasible](https://ibestuur.nl/...). Dutch municipalities surveyed on the feasibility of replacing Microsoft 365.
```

Reference in-text with `[^1]`, `[^2]`. Footnotes render at the bottom.

**Use footnotes for:** statistics, named incidents, specific reports, specific people's positions linked to their LinkedIn or organisation page.

**Don't footnote:** generic claims, common knowledge, the metaphors.

## After writing

Tell the user:
1. To drop the hero image asset at the `image:` path if a placeholder was used.
2. That the post will appear on `<app>.conduction.nl/blog/<slug>` (or `/academy/<slug>`) once merged and deployed.
3. That `documentation` branch (not `development`) is the canonical docs deploy branch for the fleet.
4. To run `npm start` in the target docs-site to preview the rendered post — design-system components only show their real weight in the rendered preview.
