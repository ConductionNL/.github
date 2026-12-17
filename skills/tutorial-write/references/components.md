# Components — tutorial-specific MDX cheatsheet

Academy tutorials draw from three sources:

1. **`@conduction/docusaurus-preset/components`** — Conduction-specific. The required Outcomes/Prerequisites/NextSteps + supporting components.
2. **`@theme/Tabs` + `@theme/TabItem`** — standard Docusaurus tabs, used for OS-specific commands.
3. **`@theme/Details`** — standard Docusaurus collapsible, used for Test-yourself hint/answer pairs.

`@docusaurus/BrowserOnly` shows up in two tutorials with client-only widgets — rare, only if the tutorial includes an interactive component.

## Import block (top of every tutorial)

```mdx
import {
  Outcomes,
  Outcome,
  Prerequisites,
  PrerequisiteItem,
  NextSteps,
  NextStep,
  HexCard,
  ContactCta,
  Pill,
  Eyebrow,
  Button,
} from '@conduction/docusaurus-preset/components';
import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';
import Details from '@theme/Details';
```

Drop unused imports — the linter flags them. The atomic primitives (`Pill`, `Eyebrow`, `Button`, `HexBullet`, `HexThumbnail`, `SectionHead`, `AuthorByline`, `Card`) live in the same barrel and import the same way; add them on demand from the [atomic primitives section](#atomic-primitives) below.

---

## Required components (every tutorial)

### `<Outcomes>` + `<Outcome>`

The contract with the reader. Always present. 3–5 outcomes.

```mdx
<Outcomes title="What you'll learn">
  <Outcome>How to import the canonical Woo register into OpenRegister.</Outcome>
  <Outcome>How to add ten schemas, one per Woo information category.</Outcome>
  <Outcome>How to set up a working starting point for creating publications and attaching files.</Outcome>
</Outcomes>
```

Title variations: `"What you'll learn"`, `"What you'll learn in this part"`, `"What you'll have at the end of Part 0"`, `"What you'll have built"`.

### `<Prerequisites>` + `<PrerequisiteItem>`

What the reader needs before starting. Always present. 2–4 items.

```mdx
<Prerequisites title="What you need">
  <PrerequisiteItem>A running Nextcloud with OpenRegister installed.</PrerequisiteItem>
  <PrerequisiteItem>A user with admin rights.</PrerequisiteItem>
  <PrerequisiteItem><code>curl</code> or a comparable HTTP client.</PrerequisiteItem>
</Prerequisites>
```

### `<NextSteps>` + `<NextStep>`

The close. Almost always present (omit only if the tutorial genuinely points nowhere next). 1–3 items.

```mdx
<NextSteps>
  <NextStep
    title="Part 2 — The three pipelines"
    href="/academy/hydra-tutorial-2-drie-pipelines"
    summary="How build, review, and security run as three sequential pipelines."
  />
</NextSteps>
```

Props on `<NextStep>`:
- `title` — short, action-shaped if possible
- `href` — `/academy/<slug>` (no trailing slash for academy entries)
- `summary` — one sentence on why it's the next read

---

## Frequently-used components

### `<HexCard>`

Branded card for grouping related concepts. Use in 3–5 card grids when you have a set of equally-weighted items to visualise (e.g. "the four container personas", "three skill scopes", "three architecture paths").

```mdx
<HexCard title="Al Gorithm (builder, Haiku)">
  Implements the spec. Runs <code>opsx-apply</code>. Reads the spec + ADRs, writes code, runs tests, opens a PR. Cheapest model because the work is pattern-following.
</HexCard>
```

Optional props: `icon` (an icon name from the preset's icon set), `className` (rare).

Render side-by-side via plain HTML wrapper:

```mdx
<div className="hex-grid">
  <HexCard title="...">...</HexCard>
  <HexCard title="...">...</HexCard>
  <HexCard title="...">...</HexCard>
  <HexCard title="...">...</HexCard>
</div>
```

(The preset's CSS handles the grid layout. Some tutorials use a different wrapper class; check existing tutorials in the same series for the exact convention.)

### `<ContactCta>`

Inline CTA strip. Use only when the tutorial leaves the reader with a question that a real conversation could answer.

```mdx
<ContactCta
  heading="Stuck?"
  subheading="Bring the error message to a Conduction partner, get unstuck in minutes."
  ctaText="Find a partner"
/>
```

Don't fake a CTA. If the answer is "read the docs and try again", omit.

### `<Troubleshooting>` + `<TroubleshootingItem>`

Known-issue FAQ at the end of installation/setup tutorials.

```mdx
<Troubleshooting>
  <TroubleshootingItem problem="docker compose up fails with 'port 80 already in use'">
    Another service is bound to port 80. Either stop it (often the local web server) or change the port mapping in <code>docker-compose.yml</code> to <code>8081:80</code>.
  </TroubleshootingItem>
  <TroubleshootingItem problem="The Nextcloud setup wizard does not appear">
    Check that the container is healthy: <code>docker compose ps</code>. If the status is not <em>Up (healthy)</em>, check the logs: <code>docker compose logs nextcloud</code>.
  </TroubleshootingItem>
</Troubleshooting>
```

The `problem` prop is the question or symptom; the children render the answer.

### `<AppMock>`, `<WidgetMock>`, `<SidebarMock>` — token-built screen previews

When a tutorial needs to **show** what a Conduction app looks like without taking a real screenshot, the preset ships token-built abstract mocks. They paint with design tokens only (no images, no real text, one orange accent per variant), so they stay sharp at any zoom and never go stale when the real UI moves.

```mdx
import { AppMock, WidgetMock, SidebarMock } from '@conduction/docusaurus-preset/components';

{/* Whole-app frame */}
<AppMock app="launchpad" caption />

{/* Sidebar overlaid on an app frame */}
<AppMock app="procest" sidebar={<SidebarMock kind="procest-xwiki" />} />

{/* One widget */}
<WidgetMock kind="kpi-tile" caption />

{/* Three widgets in a hex grid */}
<div className="hex-grid">
  <WidgetMock kind="kpi-tile" caption />
  <WidgetMock kind="activity-feed" caption />
  <WidgetMock kind="status-rollup" caption />
</div>
```

**`<AppMock>` props:**
- `app` — required. One of the predefined fleet variants: `launchpad`, `launchpad-tiles`, `launchpad-bi`, `launchpad-widgets`, `opencatalogi`, `openconnector`, `openregister`, `procest`, `decidesk`, `docudesk`, `larpingapp`, `nldesign`, `openwoo`, `pipelinq`, `softwarecatalog`, `zaakafhandelapp`.
- `size` — `'sm' | 'md'` (default `md`). Controls frame width.
- `sidebar` — ReactNode. A `<SidebarMock>` JSX, or any other node to render in the right-edge overlay.
- `caption` — boolean. Adds a small app-name caption below the frame.

**When to use in tutorials:**
- A docs intro page showing "here's what the app's dashboard looks like at a glance" — `<AppMock app="<slug>" caption />`.
- An architecture page showing widget composition — `<WidgetMock>` grid.
- A pattern page showing the sidebar overlay that's standard across the fleet — `<AppMock sidebar={…} />`.

**When the tutorial reader's app isn't in the fleet variants:** the `app` prop won't accept an arbitrary slug. Either:
1. Use an existing fleet variant as the demonstration (e.g. `app="launchpad"`) and note that the reader can extend the preset with their own variant later, or
2. Walk through adding a new variant to `@conduction/docusaurus-preset/src/components/AppMock/variants/` and registering it in the `VARIANTS` map. The design-system repo's `SKILL.md` documents the "app glyphs" and "status palette" conventions for new variants.

The mocks render token-built, so they degrade gracefully on docs sites that don't load the brand CSS. They're a strict preferred alternative to embedded screenshots whenever the tutorial is about the *pattern* rather than the literal pixels.

---

## Standard Docusaurus components for tutorial use

### `<Tabs>` + `<TabItem>` — for OS-specific commands

Use whenever a command differs across Windows / Mac / Linux. The `groupId="os"` makes the choice sticky across pages.

```mdx
<Tabs groupId="os">
  <TabItem value="windows" label="Windows">

    Open PowerShell and run:

    \`\`\`powershell
    docker compose up -d
    \`\`\`

  </TabItem>
  <TabItem value="mac" label="Mac">

    Open Terminal and run:

    \`\`\`bash
    docker compose up -d
    \`\`\`

  </TabItem>
  <TabItem value="linux" label="Linux">

    Open a terminal and run:

    \`\`\`bash
    docker compose up -d
    \`\`\`

  </TabItem>
</Tabs>
```

For OS auto-detection on first visit (so the reader lands on the right tab without picking), wrap with a small inline `OSTabs` helper. The `nextcloud-lokaal-draaien` tutorial has the reference implementation — copy that pattern if needed.

### `<Details>` — for Test-yourself quizzes

Collapsible content. The canonical use is `Hint` + `Answer` pairs:

```mdx
**Question 1:** Why does Hydra use four separate container personas instead of one big agent?

<Details summary="Hint">
  Think about what each persona has access to and what they don't.
</Details>

<Details summary="Answer">
  Separation of concerns. The builder never sees the review, the reviewers never see the spec, the applier has no write access. A mistake in one stage cannot cascade. Plus each persona uses the right model for its job.
</Details>
```

Two to four questions per quiz. Questions test understanding, not memorisation.

---

## Standard Markdown admonitions

Five flavours, all work inside `.mdx`:

```mdx
:::tip Recommended first
Take the OpenSpec tutorial series first.
:::

:::note
Authors can also use a custom theme by passing the `theme` prop.
:::

:::warning
This will overwrite existing data.
:::

:::danger
Never run this on production data without a backup.
:::

:::info Context
La Suite (FR) and openDesk (DE) are comparable projects.
:::
```

Heaviest use is `:::tip Recommended first` at the top of a tutorial for prerequisite cross-references, and `:::warning` for common pitfalls inside steps.

---

## Atomic primitives

The preset publishes a small set of **atomic primitives** — single-purpose visual building blocks that the molecules above (Outcomes, HexCard, Troubleshooting) are built from. Tutorials reach for them when the writer needs more semantic weight than a plain Markdown bullet but less structure than a full molecule.

The full set (from `@conduction/docusaurus-preset/components/primitives`):

| Primitive | What it is | Tutorial fit |
|---|---|---|
| `<Pill>` | Inline-flex chip with optional hex bullet — status badges, version tags | **High** — release status, mode flags, prerequisite chips |
| `<Eyebrow>` | Uppercase Plex-Mono caption with leading hex bullet — sits above section headings | **Medium** — section spine in long app-setup tutorials |
| `<Button>` | Branded primary/secondary/ghost CTA, renders as `<a>` when `href` is set | **Medium** — install-now CTAs, view-on-Codeberg link, end-of-tutorial follow-up |
| `<HexBullet>` | The 12×14 pointy-top brand bullet — used inside Eyebrow and Pill, occasionally standalone | **Low** — only as an inline accent before a checklist item |
| `<HexThumbnail>` | 44×50 hex-shaped image container — used for icon tiles and small thumbnails | **Low** — diagram thumbnails, persona avatars |
| `<SectionHead>` | Eyebrow + heading combo, pre-styled | **Low** — `##` Markdown headings already handle this for most tutorials |
| `<AuthorByline>` | Avatar + name + role line | **Low** — Docusaurus handles author metadata; only useful if a tutorial cites a specific person inline |
| `<Card>` | Generic card surface (HexCard is the branded molecule built on top) | **Low** — tutorials prefer HexCard |

### When to reach for an atomic primitive

The rule of thumb: **primitives carry meaning, decoration is plain Markdown's job.** Don't sprinkle Pills and Buttons for visual texture. Use them where the semantic weight earns the visual weight.

Two questions before adding a primitive:

1. **Would a plain Markdown construct do the same job?** If yes, use Markdown. A Pill that says "STABLE" earns its place; a Pill that says "Step 1" doesn't — the `## Step 1:` heading already does the work.
2. **Does the primitive appear at least twice in the tutorial, or is it load-bearing in a single spot?** A single decorative Eyebrow is a tell. A single end-of-tutorial Button to "Install OpenRegister now" is load-bearing.

### `<Pill>` — status, mode, and prerequisite chips

The most useful primitive for tutorials.

```mdx
<Pill bullet>STABLE</Pill>
<Pill bullet bulletColor="var(--c-orange-knvb)">BETA</Pill>
<Pill bullet bulletColor="var(--c-cobalt-700)">REQUIRES ADMIN</Pill>
<Pill tone="solid" color="var(--c-cobalt-700)">v2.7.0</Pill>
```

Props:
- `bullet` (boolean) — show the leading hex bullet
- `bulletColor` (CSS colour / token) — colour the bullet. Green is implicit; KNVB orange = `var(--c-orange-knvb)` signals beta; cobalt signals neutral/info
- `tone` — `default` (cobalt-50 bg) or `solid` (filled bg, white text)
- `color` (CSS colour / token) — only used with `tone="solid"` to fill the chip

Tutorial uses:
- **Inline release status** in the opening — *"DocuDesk <Pill bullet>STABLE</Pill> ships document signing as a built-in Nextcloud workflow."*
- **Prerequisite chips** above the `<Prerequisites>` block — *"<Pill bullet bulletColor='var(--c-cobalt-700)'>REQUIRES ADMIN</Pill> <Pill bullet>NC ≥ 30</Pill>"*
- **Version tags** next to `npm install` commands — *"Install nextcloud-vue <Pill tone='solid' color='var(--c-cobalt-700)'>v8.39.0</Pill>"*

Don't use Pills as a substitute for prose. *"The app is <Pill>fast</Pill>"* is decoration, cut it.

### `<Eyebrow>` — section spine for long tutorials

Useful in app-setup tutorials and long series parts to give the reader a visible spine — *Installation, Configuration, Verification* — above each cluster of `##` Step headings.

```mdx
<Eyebrow>Installation</Eyebrow>

## Step 1: Check the prerequisites

...

<Eyebrow>Configuration</Eyebrow>

## Step 4: Open the settings panel

...
```

Props:
- `bullet` (default `true`) — show the leading hex bullet
- `bulletColor` — override the default KNVB orange
- `as` — render as a different tag (default `div`)

Don't use Eyebrows in short tutorials (under 6 steps). The spine adds noise where the numbered headings already speak.

### `<Button>` — the install-now CTA

The natural fit is the end-of-install close: *"Now install it"* / *"View on Codeberg"* / *"Read the spec"*. One or two, never a row of five.

```mdx
<Button href="https://apps.nextcloud.com/apps/openregister">Install from the Nextcloud app store</Button>
<Button variant="secondary" href="https://codeberg.org/Conduction/openregister">View on Codeberg</Button>
<Button variant="ghost" icon="github" href="https://github.com/ConductionNL/openregister">View on GitHub →</Button>
```

Variants:
- `primary` — cobalt fill, white text (default)
- `secondary` — white bg, cobalt border, cobalt text
- `ghost` — plain text + arrow, for on-white surfaces
- `on-dark-primary` / `on-dark-secondary` / `on-dark-tertiary` — variants for cobalt-bg sections (rare in tutorials)

Other props:
- `href` — when present, renders as `<a>`; without it, renders as `<button>` (rare in tutorials — tutorials are static)
- `tone="orange"` — flips primary CTA to KNVB orange for tutorials about an orange-accent app (e.g. launchpad)
- `icon` — `"github"`, `"codeberg"`, or a custom React node before the label

Don't use Buttons where `<NextStep>` would do the job — Buttons are for one-off external actions; `<NextStep>` is for the next read inside the academy.

### `<HexBullet>`, `<HexThumbnail>`, `<SectionHead>`, `<AuthorByline>`, `<Card>` — rare in tutorials

- `<HexBullet size="sm" color="var(--c-mkb)" />` inline before a checklist item — only when the writer specifically wants the brand bullet pattern over a Markdown `-`. Almost never the right choice for tutorials; Markdown bullets carry meaning fine.
- `<HexThumbnail src="..." alt="..." />` — for inline diagram thumbnails when a small preview is enough. Most tutorials use a full `![alt](path)` image instead.
- `<SectionHead eyebrow="Installation" title="Step 1: Check the prerequisites" />` — bundles Eyebrow + heading. Usually MDX's `##` does this in fewer characters.
- `<AuthorByline name="..." role="..." />` — Docusaurus author frontmatter is the canonical source; only reach for this primitive if a tutorial inline-cites a specific person (rare).
- `<Card>` — the generic card. Tutorials prefer `<HexCard>` which is the branded molecule.

If you find yourself reaching for one of these five in a tutorial, double-check that the simpler Markdown construct isn't enough.

---

## What we don't use

These look tempting but aren't part of the tutorial convention:

- **`<details>`** (HTML) — use the Docusaurus `<Details>` component instead. Cleaner styling.
- **`<DetailHero>`** — this is for marketing pages. Tutorials open with a plain paragraph.
- **`<PullQuote>`** — this is for opinion pieces (blog-write). No place in tutorials.
- **`<CtaBanner>`** — same, marketing.
- **Custom React components** unless the tutorial genuinely needs one (the `nextcloud-lokaal-draaien` `OSTabs` is the one canonical example).

If you find yourself wanting a component that doesn't exist yet, the answer is usually a simpler combination of what already does. If genuinely missing, add it as a Step 9 reflection so it gets considered for the preset.
