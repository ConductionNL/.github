# Design-system components for blog enrichment

Conduction blogs are visually enriched with components from **`@conduction/docusaurus-preset`** (v3.12.0+). The preset lives at `apps-extra/design-system/docusaurus-preset/` and is consumed by every Conduction docs-site.

**Critical:** components only render in `.mdx` files. A `.md` blog post gets standard Markdown + admonitions only. **This skill outputs `.mdx` for Conduction sites, `.md` for rubenlinde.nl.**

## Import block (top of every Conduction `.mdx` post)

```mdx
import { DetailHero, PullQuote, Outcomes, Outcome, Prerequisites, PrerequisiteItem, HexCard, ContactCta, CtaBanner, Section, SectionHead, FeatureList, FeatureItem } from '@conduction/docusaurus-preset/components';
```

Only import what the post uses. See [../assets/blog-template.mdx](../assets/blog-template.mdx) for the typical set.

---

## Component cheatsheet (blog-relevant subset)

### `<DetailHero>` — masthead

Big branded opener with title, tagline, optional crumb and CTA. Use at the top of every blog. Replaces the plain `# title` Markdown heading visually.

```mdx
<DetailHero
  title="Nextcloud is your platform. You just refuse to see it."
  tagline="Every European sovereign-workplace project lists Nextcloud as cloud storage. That framing will cost you in year three."
  primaryCta={{ label: "Continue", href: "#suite-workspace-platform" }}
  icon="lightbulb-on-outline"
  crumb="Opinion"
/>
```

**Use it:** every blog. Title = thesis. Tagline = the second-hook sentence.

### `<PullQuote>` — editorial callout

Big display-size quote, optionally attributed. Use at the responsibility-flip moment or at the metaphor punch.

```mdx
<PullQuote variant="hero" eyebrow="The point">
  You buy a suite. You use a workspace. You inhabit a platform.
</PullQuote>
```

With attribution:

```mdx
<PullQuote attribution="Claudia van Kruistum, SURF" role="HAVEN+ panel">
  Those macros are not a shortcoming of open source.
</PullQuote>
```

**Use it:** one to two per post, max. Reserve for thesis statements and load-bearing observations.

### `<Outcomes>` + `<Outcome>` — what the reader walks away with

Orange-checkmarked list. Use at the close just before the final paragraph.

```mdx
<Outcomes title="What you can do this week">
  <Outcome>Call Nextcloud by its proper name in your next tender</Outcome>
  <Outcome>Ask your integrator which layer is the platform</Outcome>
  <Outcome>Build one Microsoft-bound workflow on top of Nextcloud. Document what broke.</Outcome>
</Outcomes>
```

**Use it:** when the close has actionable steps. Skip if the post closes on a metaphor or rhetorical line.

### `<Prerequisites>` + `<PrerequisiteItem>` — context the reader needs

Same shape as Outcomes, different framing. Rarely needed for opinion blogs.

### `<HexCard>` — branded card with hex icon

For contrast blocks, sidebars, or grouping related points. Two side-by-side `<HexCard>` blocks make a strong "what they say vs what happens" visual.

```mdx
<HexCard title="What the slide deck says" icon="balloon">
  Nextcloud is the cloud-storage component of our sovereign workplace.
</HexCard>

<HexCard title="What is actually true" icon="hammer-screwdriver">
  Nextcloud is the platform on which the whole workplace runs.
</HexCard>
```

**Use it:** for contrast blocks. One pair per post if you use them at all.

### `<CtaBanner>` — closing CTA

Inline CTA strip near the end. Use when the close has a clear "go here next" link.

```mdx
<CtaBanner
  title="Want help getting from suite to platform?"
  primaryCta={{ label: "Talk to Conduction", href: "https://conduction.nl/contact" }}
/>
```

**Use it:** only when the action is real. Don't fake a CTA.

### `<Section>` + `<SectionHead>` — structural wrappers

When the post is long enough to benefit from section breaks. Most blogs aren't long enough; Markdown `##` headings work fine.

```mdx
<SectionHead eyebrow="Diagnosis" title="Why this is going to hurt in 2027" />
```

### `<FeatureList>` + `<FeatureItem>` — feature grid

Rarely useful in opinion blogs. Skip unless the post has a genuine list of equally-weighted points.

---

## Standard Markdown admonitions (work in `.mdx` too)

For lighter callouts that don't deserve a `<PullQuote>` or `<HexCard>`:

```mdx
:::tip Works
Start with one workflow. Not fifteen.
:::

:::warning Common mistake
Treating the migration as technical. It is organisational.
:::

:::danger Hard
If your procurement still demands "Microsoft compatibility", you are the problem.
:::

:::info Context
La Suite (FR) and openDesk (DE) are comparable projects. One shops components, one builds everything itself.
:::
```

---

## Visualisation patterns by blog type

### Provocative opinion piece (lock-in style)

- `<DetailHero>` at top with the thesis as title
- One `<PullQuote variant="hero">` at the responsibility-flip moment
- `<Outcomes>` at the close with concrete actions
- Optional `<CtaBanner>` if the close has a real action link

### Policy critique (coalition-agreement style)

- `<DetailHero>` at top
- Two `<HexCard>` blocks contrasting promise vs delivery
- One `<PullQuote>` for the strongest sentence
- `:::warning` admonition for the specific gap

### Personal reflection (FOSDEM-train style)

- `<DetailHero>` at top with the framing line as tagline
- No `<HexCard>` contrast — that breaks the reflective tone
- One `<PullQuote>` mid-piece for the line you want to land
- No `<Outcomes>`; close on a sentence, not a list

### Diagnostic explainer (provocative-question opener)

- `<DetailHero>` at top
- Inline stats called out with `:::info` blocks
- One `<PullQuote>` for the flip
- `<Outcomes>` if there's an action close

---

## Charts and data graphics (hand-built inline SVG)

When a post needs graphs (bar, line, timeline, pyramid, stat tiles), **hand-build inline SVG in the `.mdx`** rather than importing a chart library. It renders natively in MDX, needs no dependency, scales responsively, and theme-swaps through CSS variables. This is how the "This is going to hurt" series (2026-08-10) carried eleven charts.

Recipe:

1. **Load the `dataviz` skill** and validate the palette before drawing. Run its validator against the brand hexes for **both** light and dark surfaces: `node scripts/validate_palette.js "<hex,hex,…>" --mode light` then `--mode dark`. The Conduction brand set that passed: light `#3560B2, #F36C21, #0082C9` and dark `#6E8FD0, #E8641B, #2E9AD6` (a slightly lifted cobalt because the raw `#21468B` fails the lightness band). Brand orange fails contrast alone, so always carry direct labels on orange marks.
2. **One scoped `<style>` block** at the top of the post defines chart CSS with `--chart-c1/2/3` custom properties and a `html[data-theme='dark']` override that swaps them. Text uses `var(--ifm-font-color-base)` / `--ifm-color-emphasis-*`, never a hardcoded ink colour; grid lines use `--ifm-color-emphasis-200`. Reuse the same block across a series for one visual language.
3. **Each chart is a `<figure>`** with a `<svg viewBox="0 0 W H" role="img" aria-label="…">`, `<title>` tooltips on every data mark for the native hover layer, and a `<figcaption>`.
4. **Honesty in the caption.** Anchor any indicative or projected curve to real cited endpoints and say so ("shape reconstructed from reported drawdowns", "dashed section is a projection"). Never present a hand-drawn trend as a published dataset.

## Hard rules

- One masthead per post — `<DetailHero>` on sites that use it, or the swizzled FeaturedCard hero on conduction.nl academy (built from frontmatter, do NOT add a DetailHero there). At the top. Always.
- Maximum two `<PullQuote>` per post. Earn each one.
- Maximum one `<HexCard>` pair per post.
- Don't import a component you don't use — the linter flags it.
- Brand colours come from the preset CSS variables; do not inline hex colour values.
- Test the post renders by running `npm start` in the target docs-site. If you can't run it, tell the user that's the next step.
