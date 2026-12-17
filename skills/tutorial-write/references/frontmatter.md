# Frontmatter — academy tutorial schema

Every academy tutorial lives at:

```
conduction-website/academy/YYYY-MM-DD-<slug>/index.mdx
```

A directory per tutorial (mandatory — `2026-05-07-woo-register-opzetten/index.mdx`, not `2026-05-07-woo-register-opzetten.mdx`). The directory can also hold images and other assets the tutorial references.

## The schema

```yaml
---
slug: woo-register-opzetten
title: Set up a Woo register in OpenRegister
contentType: tutorial
authors: [conduction]
date: 2026-05-07
summary: Import the canonical Woo register into OpenRegister. One API call, ten TOOI categories, ready to store publications.
tags: [Woo, OpenRegister, Publications, TOOI, Open data, Tutorial series]
apps: [openregister, openwoo]
durationMinutes: 10
series: woo-tutorial
partNumber: 1
---
```

## Field rules

### `slug` — required

Kebab-case, ASCII only, recognisable a year from now. Matches the directory name (the date prefix is stripped). Five to seven words typically.

Series convention: `<series-slug>-<part-name>` — e.g. `hydra-tutorial-1-wat-is-hydra`, `build-an-app-tutorial-3-calendar`. Standalone: just the descriptive slug — `nextcloud-lokaal-draaien`.

### `title` — required

The promise of the tutorial. Direct, scannable, sentence case (except for proper nouns and the optional " — Part N: " segment in series).

**Standalone titles** are direct verb phrases:
- `Run Nextcloud locally with Docker`
- `Set up a Woo register in OpenRegister`
- `Build your first Conduction app, end to end`
- `Spec-driven development with OpenSpec — let the AI write the code, you write the context`

**Series titles** follow `<Tool> tutorial series — Part N: <Subtopic>`:
- `Hydra tutorial series — Part 1: What is Hydra?`
- `Build a Nextcloud app on the Conduction stack — Part 3: Schema-driven integrations`
- `Claude Skills tutorial series — Part 2: Writing your first skill`

Use double quotes if the title contains a colon or other YAML-significant characters.

### `contentType` — required

Always `tutorial` for this skill's output. Other values exist in academy (`opinion` for blog posts) but the tutorial skill only ever sets `tutorial`.

### `authors` — required

Always `[conduction]` for tutorials. This is the load-bearing distinction from blogs: tutorials are corporate-bylined, blogs are persona-bylined. Don't add personal authors to a tutorial — if a personal voice is needed, it's a blog post, not a tutorial.

The `conduction` author maps to an entry in the site's `authors.yml` (already configured, no setup needed).

### `date` — required

`YYYY-MM-DD`. Today's date when the tutorial is first published. Used for chronological ordering on the academy index and for the URL date prefix.

Some tutorials in a series share the same date if published together (e.g. all six `2026-05-12-hydra-tutorial-N-*` entries). That's fine; the order on the index is by `partNumber` within the series.

### `summary` — required

One sentence. 150–300 characters typically. The hook on the academy index. Should answer: *what will the reader build or learn?*

**Good examples** (from existing tutorials):
- `Import the canonical Woo register into OpenRegister. One API call, ten TOOI categories, ready to store publications.`
- `Five steps, half an hour. After that you have a clean Nextcloud running on your laptop — even if you have never used Docker or a terminal before.`
- `From a blank Nextcloud to a published app in the store. Schemas, registers, and an OpenConnector flow.`

**Avoid**:
- "In this tutorial we will explore..." (throat-clearing — start with the outcome)
- Vague claims ("...to give you a better understanding of...")
- Marketing tone

### `tags` — required

Array of capitalised topic tags. 3–6 tags typically. Mix of:
- **Apps mentioned** — `OpenRegister`, `OpenConnector`, `DocuDesk`, `LaunchPad`
- **Topics** — `App development`, `Schemas`, `WOO`, `AI`, `Tutorial series`
- **Tools** — `Docker`, `Claude Code`, `Hydra`, `nextcloud-vue`, `Manifest`
- **Concepts** — `Architecture`, `Spec-driven`, `ADR`

Reuse existing tags where possible (check 5–10 recent tutorials). New tags are fine when genuinely new; capitalise the first letter and any proper nouns.

If the tutorial is part of a series, include `Tutorial series` in the tags.

### `apps` — optional

Array of related app slugs (lowercase). Used by the academy site to relate the tutorial to app pages.

```yaml
apps: [openregister, openconnector]
```

Common slugs: `openregister`, `opencatalogi`, `openconnector`, `docudesk`, `openwoo`, `launchpad`, `pipelinq`, `decidesk`, `larpingapp`, `procest`, `nldesign`.

Omit when the tutorial doesn't touch any specific app (e.g. tooling tutorials like the Claude Skills series).

### `durationMinutes` — required

Honest estimate of how long the tutorial actually takes to complete. Not aspirational. Range from existing tutorials: 10 to 45 minutes.

Calibration:

| Duration | Typical shape |
|---|---|
| **10 min** | One concept, 2–3 steps, ~225 lines of MDX |
| **15 min** | Single deliverable, 3–5 steps, ~300 lines |
| **18–22 min** | Multi-step deliverable, 4–6 steps, ~350–400 lines |
| **25–30 min** | Setup + multi-step, 5–7 steps, ~450–550 lines |
| **35–45 min** | Substantial build, 6–8 steps including verification, ~450+ lines |

If you can't estimate honestly, the tutorial isn't ready. Don't ship aspirational durations — they break trust.

### `series` — optional (required if `partNumber` is set)

The slug of a tutorial series. Existing series:

- `build-an-app-tutorial` — Build a Nextcloud app on the Conduction stack (parts 0–6+)
- `hydra-tutorial` — Hydra agentic CI/CD platform (parts 1–6)
- `openspec-tutorial` — OpenSpec workflow (parts 1–2+)
- `claude-skills-tutorial` — Claude Skills authoring (parts 1–4)
- `woo-tutorial` — Dutch Open Government Act compliance (parts 1+)

A new series adds a new slug here. Naming convention: `<topic>-tutorial`.

### `partNumber` — optional (required if `series` is set)

Integer. The position of this tutorial in its series.

Two conventions exist:
- **0-indexed** — `build-an-app-tutorial` starts at `partNumber: 0` (the "Three paths, one curriculum" orientation part is Part 0)
- **1-indexed** — `hydra-tutorial`, `openspec-tutorial`, `claude-skills-tutorial`, `woo-tutorial` all start at `partNumber: 1`

Pick the convention that matches the series. If starting a new series:
- Use 0 if you have a true orientation/overview part before the first hands-on part
- Use 1 if every part is hands-on from the start

The skill detects existing series and picks the next number automatically.

## After the frontmatter

The first content block in the file is the imports:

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
} from '@conduction/docusaurus-preset/components';
```

Only import what the tutorial actually uses. See [components.md](components.md) for the cheatsheet.

Then optional `:::tip Recommended first` admonitions, then the opening paragraph, then `{/* truncate */}`, then `<Outcomes>` and `<Prerequisites>`. See [structure.md](structure.md) for the full layout.

## After writing

Tell the user:

1. The file path: `conduction-website/academy/YYYY-MM-DD-<slug>/index.mdx`
2. To run `npm start` in `conduction-website/` to preview
3. If this is a new part in an existing series, **the previous part's `<NextSteps>` should be updated** to point at this new part. Don't edit the previous part automatically — flag it for the writer.
4. If the tutorial references screenshots or other assets, those go alongside `index.mdx` in the same directory.
