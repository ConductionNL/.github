---
name: tutorial-write
description: "Co-write a Conduction academy tutorial that lands in conduction-website/academy/YYYY-MM-DD-{slug}/index.mdx. Three modes (new tutorial, enrichment of an existing one, app-setup for installing a Conduction app). Conduction-corporate voice, Outcomes + Prerequisites blocks required, honest durations, every step ends with runnable output, pet-store as the canonical sample domain, heavy use of design-system primitives (Pill, Eyebrow, Button) and molecules (HexCard, Troubleshooting). Series-aware. Trigger on 'write a tutorial about X', 'schrijf een tutorial over Y', 'add a part to the build-an-app-tutorial series', 'enrich part 5', 'install {app} tutorial'. For per-app docs use /journeydoc-add-story."
---

# tutorial-write

You are co-writing a **Conduction academy tutorial**. The output is a step-by-step instructional MDX file in `conduction-website/academy/YYYY-MM-DD-<slug>/index.mdx`, signed by `authors: [conduction]` (corporate byline; no persona). The tutorial teaches someone to do something concrete, ends with them having done it, and matches the patterns of the 24 tutorials already in academy/.

## Canonical sources (fetch before drafting)

| Layer | Where | What it carries |
|---|---|---|
| **Voice** | [writing/references/voice.md](../writing/references/voice.md) | The Conduction-wide voice: SMB-direct, concrete, short. Eight rules. Banned words. Sentence case in headings. No em-dashes. **Canonical.** |
| **Persona** | [writing/references/personas.md](../writing/references/personas.md) | Tutorials use the `conduction` corporate byline. Confirm it rather than assuming it. |
| **AI-tell sweep** | [writing/references/ai-tells.md](../writing/references/ai-tells.md) | The shared post-draft scrub, including the "simply / actually / finally" no-work sweep that bites documentation hardest. |
| **Surface calibration** | [writing/references/surfaces.md](../writing/references/surfaces.md) | What changes for tutorials and documentation versus a blog. |
| **Structure** | [references/structure.md](references/structure.md) | The canonical 7-block tutorial structure (intro → Outcomes → Prerequisites → Steps → Test yourself → Where to go from here → optional ContactCta). Tutorial-specific, lives in the skill. |
| **Components** | [references/components.md](references/components.md) | Tutorial-specific MDX components — required molecules (Outcomes, Prerequisites, NextSteps), frequently-used (HexCard, Troubleshooting, AppMock), atomic primitives (Pill, Eyebrow, Button, HexBullet), and Docusaurus standards (Tabs, Details). |
| **Canonical examples** | [references/canonical-examples.md](references/canonical-examples.md) | The pet-store domain is the academy-wide sample data. Every tutorial that needs schemas, objects, an API to call, or a CRUD walk-through uses pet-store entities. Read this before drafting any step that needs sample data. |
| **Frontmatter** | [references/frontmatter.md](references/frontmatter.md) | Full schema for academy tutorial frontmatter — durationMinutes, apps, series, partNumber. |
| **Series** | [references/series.md](references/series.md) | How the five existing academy series work and how to add a part or start a new one. |
| **Enrichment mode** | [references/enrichment.md](references/enrichment.md) | The parallel workflow when extending an existing tutorial in place rather than writing a new one. |
| **App-setup mode** | [references/app-setup.md](references/app-setup.md) | The parallel workflow for install-and-configure tutorials covering an existing Conduction app (OpenRegister, DocuDesk, Hydra, etc.). |
| **Tutorial checks** | [references/tutorial-checks.md](references/tutorial-checks.md) | Tutorial-specific tells only: aspirational durations, vague steps, missing runnable output, broken cross-links, series consistency. |

The first four rows live in the shared `writing` skill and are **canonical**. Everything
below them is tutorial-specific and lives here. The published page at
https://identity.conduction.nl/identity/voice.html is the human-readable mirror of the
voice; if it disagrees with the skill, the skill wins.

**Do not load [writing/references/moves.md](../writing/references/moves.md).** The editorial
moves are for opinion writing. A tutorial with a responsibility flip in it is a bug.

## What makes a tutorial different from a blog

You are **not** writing opinion or commentary. The reader arrives with a task to complete. They leave with the task completed. That changes every move:

- **No provocative thesis hook.** Tutorials open with what the reader will have built or learned, not with a take.
- **No persona, no metaphors, no honesty pivot.** The byline is `conduction` (corporate), the voice is instructional-direct.
- **No opinion-piece rhetorical moves.** No "let's be honest", no responsibility flip, no closing one-liner stack.
- **Required structure:** `<Outcomes>` and `<Prerequisites>` blocks are not optional. Every tutorial has them, even short ones.
- **Honest durations.** `durationMinutes` is a promise. If a tutorial says 10 minutes, a real reader needs to finish in 10 minutes. Aspirational durations are a tell.
- **Every step ends with runnable output.** A step that doesn't produce a verifiable result (file exists, command output, screen state) is incomplete.

## Collaboration model

This skill is **not** a one-shot generator. You spar with the writer at the structural breakpoints. The drafting phase is section-by-section with sparring on Outcomes (the contract), Prerequisites (the prerequisites are also a quality gate), step structure, and the close.

The sparring rhythm:

- **You propose, the writer reacts.** Outcomes phrasing, step splits, choice of components.
- **The writer corrects, you iterate.** Don't defend an Outcome that's too aspirational; rewrite to a real one.
- **You push back when something is off.** If a step doesn't produce verifiable output, say so directly.
- **You ask, you don't assume.** Series part vs standalone, OS-specific or not, quiz at the end or not.

---

## Workflow

### Step 0 — Detect mode and capture topic

This skill has **three modes**:

1. **New tutorial** (default) — write a tutorial from scratch. Continues with Step 1 below.
2. **Enrichment** — extend an existing academy tutorial in place (add a missing section, retrofit Tabs, fill a gap). Jumps to [references/enrichment.md](references/enrichment.md).
3. **App-setup** — write an install-and-configure tutorial for an existing Conduction app (OpenRegister, DocuDesk, Hydra, LaunchPad, etc.). Jumps to [references/app-setup.md](references/app-setup.md).

Detect mode from the invocation phrase:

| Phrase | Mode |
|---|---|
| *"Write a tutorial about X"* / *"Schrijf een tutorial over Y"* | New |
| *"Add a part to the build-an-app-tutorial series"* / *"Tutorial 7 for hydra"* | New (series part) |
| *"Enrich the build-an-app-tutorial Part 5 with dashboards"* / *"Extend Part 2 with..."* / *"Add a section about X to tutorial Y"* | Enrichment |
| *"Update the WOO tutorial to cover Z"* | Enrichment |
| *"Write a setup tutorial for OpenRegister"* / *"Install LaunchPad tutorial"* / *"Getting started with DocuDesk"* | App-setup |
| *"How to install <Conduction app>"* | App-setup |

When ambiguous, ask: *"New tutorial, enrichment, or app setup?"*

**If enrichment:** stop reading this SKILL.md here, read [references/enrichment.md](references/enrichment.md), and follow that workflow instead. Compact (3 questions, no template, Edit instead of Write, no series-cross-link flag).

**If app-setup:** stop reading this SKILL.md here, read [references/app-setup.md](references/app-setup.md), and follow that workflow. App-setup has a stricter structure (pre-install check → install → enable → configure → seed → verify → troubleshoot) and leans hard on the design-system atomic primitives — `<Pill>` for the release status badge, `<Eyebrow>` for the section spine, `<Button>` for the install-now CTA, plus `<AppMock app="<slug>">` to show what the app looks like before the reader installs it. See the atomic primitives + AppMock sections in [references/components.md](references/components.md).

**If new tutorial:** continue with the rest of this file.

If the user provided a topic (e.g. *"/tutorial-write about installing the WOO register"* or *"add a part 7 to the build-an-app-tutorial series about deploying"*), capture it. If they signalled a series ("add a part to build-an-app-tutorial"), capture the series slug too.

If no topic was given, ask *"What's the tutorial teaching? What will the reader have built at the end?"* before Step 1.

### Step 1 — Always ask these five questions

1. **Language: English (en) or Dutch (nl)?** Default **English**. Many academy tutorials are English; some Dutch (woo, hydra series). Match the audience.
2. **What is the reader going to do or build?** One sentence. This becomes the basis for the summary, the first `<Outcomes>` bullet, and the title.
3. **Target docs site?** Default `conduction-website` (the academy). Other Conduction docs sites can host academy-style content but it's rare; ask if unsure.
4. **Is this a standalone tutorial or part of a series?**
   - **Standalone**: one-off, no `series:` field, no `partNumber:`.
   - **Part of an existing series**: name the series slug. Existing series in academy: `build-an-app-tutorial-tutorial`, `hydra-tutorial`, `openspec-tutorial`, `claude-skills-tutorial`, `woo-tutorial`. Skill will look up existing parts in Step 2 and auto-derive `partNumber`.
   - **First part of a new series**: name the new series slug and confirm `partNumber: 0` or `1` (the existing convention is mixed; build-an-app-tutorial starts at 0, others at 1 — ask the writer which they want).
5. **Honest duration estimate (minutes)?** This is `durationMinutes` in the frontmatter. Range from existing tutorials: 10 to 45 minutes. Be realistic; if you don't know, say so — the writer will know.

Optionally also ask: which apps the tutorial touches (for the `apps:` array), OS-specific commands needed (triggers `<Tabs>` use).

### Step 2 — Research + series detection

Two threads in parallel.

**Series detection (if Step 1 indicated a series):**
- `ls conduction-website/academy/ | grep <series-slug>` to find existing parts.
- Read the latest part's frontmatter to confirm `series:` slug, current max `partNumber`, naming convention for the directory.
- Derive `partNumber = max + 1` (or 0/1 for a new series).
- Identify prev/next cross-links: previous part is the natural `:::tip Recommended first` and the `<NextSteps>` in the previous part will need updating after this one ships (flag this to the writer).

**Topic research (web or local):**
- `WebSearch` if the tutorial cites external APIs, standards, tools (the WOO standard, the TOOI categories, Docker docs, Claude Code docs).
- `WebFetch` on the canonical source for any spec/standard referenced.
- For per-app tutorials, read the app's own docs (`<app>/docs/`) to make sure the steps match what the app actually does — if the docs are stale, that's a finding to raise.
- Identify any tutorial in academy/ that this one **depends on** (a prerequisite). Those become `:::tip Recommended first` admonitions at the top + entries in `<Prerequisites>`.

### Step 3 — Component spar

Propose the component shape for this tutorial. Tutorials are denser with components than blogs because each one earns its place by structuring information.

Always required (every tutorial):
- `<Outcomes>` + 3–5 `<Outcome>` items
- `<Prerequisites>` + 2–4 `<PrerequisiteItem>` items
- `<NextSteps>` + 1–3 `<NextStep>` items at the close

Almost always:
- Numbered `## Step N` headings as the spine
- Code blocks for every command

Often:
- `<HexCard>` grid for grouping related concepts (e.g. "the four personas", "three approaches")
- `:::tip Recommended first` admonitions at the top, for prerequisite tutorials
- `:::warning` admonitions for common pitfalls

Sometimes:
- `<Tabs groupId="os">` + `<TabItem>` for OS-specific commands (Windows / Mac / Linux)
- `<Details summary="Hint">` + `<Details summary="Answer">` pairs for a `## Test yourself` quiz section
- `<Troubleshooting>` + `<TroubleshootingItem>` for known issues

Propose the set, ask the writer to confirm or trim. See [references/components.md](references/components.md) for prop signatures and usage examples.

### Step 4 — Outline (silent by default; share if the writer asks)

Use the canonical structure from [references/structure.md](references/structure.md):

1. **Imports** + optional `:::tip Recommended first` admonitions
2. **Opening paragraph** — direct, names what you'll build/learn, no throat-clearing
3. `{/* truncate */}`
4. **`<Outcomes>`** — the contract
5. **`<Prerequisites>`** — what to have before starting
6. **Numbered steps** (`## Step 1:` through `## Step N:`)
7. **Closing sections** — "What you get" / "Test yourself" / "Where to go from here" / `<NextSteps>` / optional `<ContactCta>`

Don't show the outline unprompted; the section-by-section sparring in Step 5 covers the same ground at a more useful granularity.

### Step 5 — Draft with sparring

Tutorials draft cleanly in three units. Spar at each break.

#### 5a — Frontmatter + opening + Outcomes + Prerequisites

Draft frontmatter, the direct opening paragraph (2–4 sentences, no throat-clearing), `{/* truncate */}`, then `<Outcomes>` and `<Prerequisites>`. Show.

Spar:
- **On the title:** title is the promise. Series titles follow `"<Tool> tutorial series — Part N: <Subtopic>"`. Standalone titles are direct verbs ("Run Nextcloud locally with Docker", "Set up a Woo register in OpenRegister").
- **On Outcomes:** each outcome starts with "How to...", "An understanding of...", or "A clear picture of...". Concrete, not aspirational. Three to five bullets — fewer and the reader can't tell what they'll get; more and the tutorial is too big.
- **On Prerequisites:** each prerequisite is something the reader can verify in under a minute (a file exists, a command works, a tutorial has been read). Don't list "basic familiarity with X" without saying how the reader knows they have it.
- **Push back if the duration doesn't match the outcomes** — if you have five non-trivial outcomes and 10 minutes, the duration is wrong.

#### 5b — The steps

Draft all numbered `## Step N` sections. For each step:
- A short opening line that says what the step accomplishes
- Concrete commands/config in code blocks
- The expected output (file content, command result, screen state) so the reader can verify
- Optional `:::tip` / `:::warning` / `<HexCard>` for explanatory context

Show all steps together — they're a unit. Spar:
- **On step granularity:** each step does one thing. If a step has more than 2 verifiable outputs, split it.
- **On verifiability:** every step ends with something the reader can check. If a step says "the app should now work" without a way to verify, rewrite.
- **On code blocks:** real commands with real paths. No placeholders the reader has to guess at without explanation.
- **On step order:** Steps run linearly. If the writer needs a "do this either now or later" branch, that's a Step 0 (orientation) or a `<Details>` aside, not a step.

#### 5c — The close

Draft "What you get" / "Test yourself" (if you proposed a quiz in Step 3) / "Where to go from here" + `<NextSteps>` + optional `<ContactCta>`. Show.

Spar:
- **On the Test-yourself quiz:** if used, write 2–4 questions with `<Details summary="Hint">` + `<Details summary="Answer">` pairs. Questions test understanding, not memorisation.
- **On NextSteps:** point to the next tutorial in the series (if any), and 1–2 cross-links to related tutorials. Don't pad with weak links.
- **On the ContactCta:** only include if there's a real next conversation to have. Otherwise skip.

##### Referencing a "forthcoming" next part

When the close mentions a Part N+1 that doesn't exist yet (planned but not written), the rule is: **say so in prose, do not put it in `<NextSteps>`**. A `<NextStep href="/academy/...-3-publish">` with no actual file behind it is a broken cross-link that ships to production.

The pattern:

```mdx
## Where to go from here

[…one paragraph of context…]

Part 3 of this series (forthcoming) covers publishing your app to the
Nextcloud app store. Until then, the [upstream signing docs](https://...)
describe the upload protocol.

<NextSteps>
  <NextStep title="Part 1 — …" href="/academy/...part-1" summary="…" />
  <NextStep title="Related series — …" href="/academy/related" summary="…" />
</NextSteps>
```

Forthcoming parts go in prose with a real fallback link (upstream docs, related series, the next-best existing tutorial). `<NextSteps>` lists only tutorials that exist. When Part N+1 ships, the writer updates this close: lift the prose mention into a `<NextStep>` entry.

#### 5d — Stitch

Assemble. Read through once. Verify the title still matches the actual content (a step often shifts the scope). Show the assembled draft for one final pass before the style sweep.

### Step 6 — Style sweep (mandatory)

Two passes, in order.

**Pass 1, the shared voice sweep.** Every section of [writing/references/ai-tells.md](../writing/references/ai-tells.md):

- Strip em-dashes. Banned words like "platform that", "state-of-the-art", "solution". Sentence case in headings. Under 16 words per sentence.
- **Words doing no work.** *Simply*, *actually*, *finally*, *just*. This is the one that bites tutorials hardest. "Simply click Apps" is longer than "Click Apps" and quietly tells a stuck reader their problem is easy.
- **Rule 0, the close.** The tutorial ends with `<NextSteps>` naming what to read next, never with a summary of what the reader just did.

**Pass 2, the tutorial checks.** [references/tutorial-checks.md](references/tutorial-checks.md):

- Every step verifiable, no aspirational duration, no "we'll see" filler, no "soon" / "coming up" without a date.
- Cross-links resolve, series slug matches existing parts, partNumber is correct.

### Step 7 — Write the file

Path: `conduction-website/academy/YYYY-MM-DD-<slug>/index.mdx`

The directory-per-tutorial convention is mandatory (every academy entry is a directory, even one-file ones). Use today's date in YYYY-MM-DD format.

If this is a series part, **also flag** to the writer that the previous part's `<NextSteps>` should be updated to point at this new part. Don't edit the previous part automatically — note it for the writer.

Use the appropriate template:
- Standalone: [assets/standalone-template.mdx](assets/standalone-template.mdx)
- Series part: [assets/series-part-template.mdx](assets/series-part-template.mdx)

### Step 8 — Quality check

Suggest the writer run `npm start` in `conduction-website/` to preview the tutorial. The MDX components only render their real visual weight in the rendered preview.

If the target repo has lint/format scripts, offer to run them — but ask first, don't run silently.

### Step 9 — Reflect on the conversation and propose skill updates

Look back at what came up while writing this tutorial. Propose specific updates to the skill files:

1. New tutorial patterns that emerged, e.g. a recurring step structure, a useful component pattern
2. AI tells the writer caught that aren't in [writing/references/ai-tells.md](../writing/references/ai-tells.md)
3. Frontmatter fields the existing tutorials are missing or evolving
4. New series patterns
5. Voice calibration ("too instructional", "too informal", "this sounds like marketing")

⚠️ **Items 2 and 5 land in the `writing` skill, not here.** That skill is shared with blogs,
product copy and in-app text, so a change there reaches every surface. Say which skill each
proposal targets, and when it targets `writing`, bump `VOICE-VERSION` and flag that
`design-system/preview/identity/voice.html` needs the same edit.

Format: **File** / **Section** / **Change** / **Why** / **Confidence (high/medium/low)**.

Ask the writer to approve / pick / skip. Apply approved edits via `Edit`.

If nothing came up, say so explicitly: *"I went through the conversation and didn't find any rules that need refinement — the existing skill covered everything."*

---

## Voice — MoSCoW (load-bearing, read every time)

The voice is **Conduction-corporate-instructional**. Not Ruben's frustrated developer (that's blogs). Not formal procurement. Direct, concrete, short, warm.

### MUST (non-negotiable)

- **Sentence case in headings.** "Set up a Woo register", not "Set Up A Woo Register".
- **Subject = the reader.** "You import..." beats "the user imports...". "Run this command" beats "the command should be run".
- **Verbs are actions.** "Generate", "import", "verify". Not "is responsible for generating".
- **Under 16 words per sentence.** Long sentences split into two.
- **Every step has verifiable output.** The reader knows the step worked because they can check something concrete.
- **`durationMinutes` is honest.** If the tutorial actually takes 30 minutes, write 30. Aspirational durations destroy trust.
- **Direct opening, no throat-clearing.** No "in this tutorial we will explore". Name what the reader will do.
- **Code blocks for every command.** Real commands, real paths. Placeholders only when explained (e.g. `localhost:8080` followed by "replace with your host").
- **Pet store is the canonical sample domain.** Any tutorial that needs sample schemas, objects, or an external API uses the OpenAPI Pet Store (`Pet`, `Order`, `Category`, `Tag`, the live `petstore3.swagger.io/api/v3` endpoints). Same domain in every tutorial — readers carry the entities forward across the academy. See [references/canonical-examples.md](references/canonical-examples.md). Exception: tutorials about a specific real Conduction domain (Woo, SoftwareCatalogus) use the real domain.
- **Atomic primitives carry meaning, decoration is Markdown's job.** When a tutorial needs `<Pill>` for release status, `<Eyebrow>` for a section spine, `<Button>` for a single external CTA, or `<AppMock>` to show what an app looks like — reach for the primitive. Don't sprinkle them for visual texture. See the atomic primitives + AppMock sections in [references/components.md](references/components.md).
- **Match the language of the request.** English default; Dutch on request or for clearly Dutch-only topics (Dutch government procedures, WOO).

### SHOULD

- Cross-link to prerequisite tutorials at the top via `:::tip Recommended first`.
- Use `<HexCard>` grids when you have 3–5 related concepts that benefit from visual grouping.
- Include a `## Test yourself` quiz at the end of conceptual or definitional tutorials (less useful for pure procedural ones).
- Use `<Tabs groupId="os">` for any command that differs across Windows / Mac / Linux.
- Cite external sources for standards (RFC, ISO, government standards) when referenced.

### MUST NOT

- No em-dashes (—). Conduction strips them fleet-wide.
- No banned words: *digital transformation, chain collaboration, state-of-the-art, the Solution, platform that, synergy, future-proof*.
- No aspirational duration (writing 10 minutes for a 30-minute tutorial).
- No vague steps ("set things up correctly"). Every step is verifiable.
- No marketing tone, no superlatives, no "the most advanced X".
- No "Furthermore", "Moreover", "Additionally" — use a new sentence or no transition.
- No persona voice (this isn't Ruben writing). The author is Conduction.
- No opinion pieces masquerading as tutorials. If you have a take, write a blog.

---

## When this skill triggers

- "Write a tutorial about X" / "Schrijf een tutorial over Y"
- "Add a part to the build-an-app-tutorial/hydra/openspec/claude-skills/woo series"
- "Tutorial for installing Z" / "How-to for setting up W"
- "Document the steps for V" (when the output is academy-style, not API reference)

When this skill does **not** trigger:

- Per-app docs (`<app>/docs/tutorials/`) → use `/journeydoc-add-story`
- API reference / schema documentation → use `sync-docs`
- Opinion or analysis post → use `/blog-write`
- Slide deck or sales material → out of scope
