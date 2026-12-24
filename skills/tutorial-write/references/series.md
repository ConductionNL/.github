# Series — conventions and existing series

Academy tutorials often come in **series**: multi-part curricula on a single topic. Series tutorials share a `series:` slug in frontmatter, are numbered with `partNumber:`, and cross-link aggressively.

## The five existing series

| Series slug | Parts | Topic | Language | Start |
|---|---|---|---|---|
| `build-an-app-tutorial` | 0–8 | Build a Nextcloud app on the Conduction stack (canonical app-building curriculum, uses pet-store as the running domain) | English | Orientation (Part 0), build (1–6), nc-vue library (7), docs + showcase (8) |
| `hydra-tutorial` | 1–6 | Conduction's agentic CI/CD platform | English with Dutch in some titles | Hands-on from Part 1 |
| `openspec-tutorial` | 1–2+ | Spec-driven development workflow | English with Dutch in some titles | Hands-on from Part 1 |
| `claude-skills-tutorial` | 1–4 | Authoring Claude Code skills | English | Hands-on from Part 1 |
| `woo-tutorial` | 1+ | Dutch Open Government Act (WOO) compliance | English | Hands-on from Part 1 |

Two indexing conventions exist (0-indexed and 1-indexed). Don't mix within a series. New series pick a convention based on whether there's a true orientation/overview part before any hands-on work.

## Detecting an existing series

Before starting a new tutorial in a series, the skill should detect what already exists:

```bash
cd conduction-website
ls academy/ | grep "<series-slug>"
```

Read the latest part's frontmatter to confirm:
- `series:` slug matches
- `partNumber:` is the current max
- Title convention (e.g. `"<Tool> tutorial series — Part N: <Subtopic>"`)
- Directory naming convention (`YYYY-MM-DD-<series-slug>-<N>-<slug>`)

Then derive `partNumber = currentMax + 1`.

## Naming conventions

### Directory + slug

For a new part in `build-an-app-tutorial` adding "deployment":

```
academy/2026-06-01-build-an-app-tutorial-9-deploy/index.mdx
```

- Date: today
- Series slug: `build-an-app-tutorial`
- Part number: `9`
- Topic slug: `deploy`

The full slug `build-an-app-tutorial-9-deploy` becomes the URL: `/academy/build-an-app-tutorial-9-deploy`.

### Title

`"<Tool / topic> tutorial series — Part N: <Subtopic>"`

Examples:
- `"Build a Nextcloud app on the Conduction stack — Part 3: Schema-driven integrations"` (build-an-app-tutorial uses "Build a Nextcloud app on the Conduction stack" as the long-form series name)
- `"Hydra tutorial series — Part 1: What is Hydra?"`
- `"OpenSpec tutorial series — Part 2: Your first OpenSpec change"`
- `"Claude Skills tutorial series — Part 3: Skill evals — measuring whether your skill actually works"`

The long form repeats the series brand in every title so that a reader landing on Part 4 immediately knows it's part of a larger thing. Don't shorten this — the redundancy is the feature.

## Cross-linking conventions

Series parts cross-link in three places:

### 1. `:::tip Recommended first` at the top

When the current part has hard prerequisites in other tutorials (typically the previous part of the same series, or related series), add `:::tip Recommended first` admonitions immediately after the imports.

```mdx
:::tip Recommended first — the OpenSpec tutorial series
Hydra runs on OpenSpec changes. If you're not yet familiar with terms like **spec**,
**change**, **requirement** and **scenario**, take the OpenSpec tutorial series first
(parts 1 and 2, roughly 30 minutes together).
:::

:::tip Also useful first — the Claude Skills tutorial series
A large part of Hydra's internals leans on Claude Skills. If you've never written one,
take part 1 of the Claude Skills tutorial series first (10 minutes).
:::
```

One admonition per genuine prerequisite. Use them sparingly — three admonitions at the top means the tutorial is in the wrong place in the series.

### 2. `<Prerequisites>` block

Always cross-link to the previous part of the same series in `<Prerequisites>`:

```mdx
<Prerequisites title="What you need">
  <PrerequisiteItem>Part 1 read: <a href="/academy/claude-skills-tutorial-1-wat-zijn-claude-skills">What are Claude Skills?</a></PrerequisiteItem>
  <PrerequisiteItem>Claude Code installed, and a working session in any Git repo.</PrerequisiteItem>
</Prerequisites>
```

### 3. `<NextSteps>` at the close

Series parts almost always close with `<NextSteps>` pointing at the next part:

```mdx
<NextSteps>
  <NextStep
    title="Part 3 — Skill evals"
    href="/academy/claude-skills-tutorial-3-skill-evals"
    summary="Measuring whether your skill actually works. Should-trigger / should-not-trigger lists, deterministic evals, and how to wire them into CI."
  />
  <NextStep
    title="Hydra tutorial series — Part 4: Skills"
    href="/academy/hydra-tutorial-4-skills"
    summary="A companion read: how Hydra uses skills in its own pipeline."
  />
</NextSteps>
```

One to three items. Always the next part of the same series first. Cross-links to other series come second.

## Updating the previous part's `<NextSteps>`

**This is the most-forgotten step.** When adding Part N+1 to a series, the existing Part N's `<NextSteps>` needs to be updated to point at the new Part N+1.

Don't edit Part N automatically — the skill flags this for the writer at the end of Step 7:

> *I shipped Part 4. Part 3's `<NextSteps>` still doesn't know about Part 4 — open `academy/2026-05-15-claude-skills-tutorial-3-skill-evals/index.mdx` and update the `<NextSteps>` block.*

Series readers go part → part via these cross-links. A missing or stale `<NextSteps>` strands the reader at the previous part.

## Starting a new series

Three things to set up:

1. **Pick a slug.** Convention: `<topic>-tutorial`. Examples: `n8n-tutorial`, `openconnector-tutorial`, `journeydoc-tutorial`. Don't reuse an existing slug.
2. **Decide 0-indexed or 1-indexed.** Use 0 if your first part is true orientation (e.g. "Three paths" comparison, "What is X?" overview without action). Use 1 if every part is hands-on.
3. **Plan the arc, write Part 1.** A series with one part isn't a series — it's a standalone with aspiration. Sketch parts 2 and 3 at least in outline before shipping Part 1, so you know the arc is real.

Don't ship a "Part 1" if you're not confident a Part 2 is coming. Better to ship as standalone and add `series:` later when Part 2 is genuinely planned.

## When a series stops

Series don't have to end neatly. If Part 6 is the natural endpoint, that's fine — just don't promise a Part 7 in the close.

If the series goes stale (last part > 6 months old, the underlying tech moved), either:
- Ship a Part N+1 that updates the picture and lands the series
- Or add a `:::warning` admonition to recent parts noting the series predates a major change in X, with a pointer to a more recent standalone tutorial

Don't silently let series rot. Readers find them, follow them, and lose trust when they hit a Part 4 that references a removed CLI command.

## Running-example data in a series

Every part of a series shares one sample domain so the reader doesn't context-switch between parts. The academy-wide default is **pet store** for any sample schemas, objects, or API calls. The decision criteria (when to use it, when not to, the canonical schemas, the API endpoints) live in [canonical-examples.md](canonical-examples.md). The only series-specific rule: **don't mix sample domains across parts of the same series**. If Part 2 introduces pet-store entities, Part 5 still uses them. If a later part needs a domain not covered by pet-store (a real Conduction product, the reader's own data), it switches once and explains why in the opening paragraph.

The narrow exception: a series whose subject *is* a real Conduction domain — `woo-tutorial` for WOO, a future `hydra-tutorial` part for Hydra specs — uses the real domain throughout. That's pre-decided by the series topic, not a per-part choice.
