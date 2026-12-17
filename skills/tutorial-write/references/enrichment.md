# Enriching mode — extend an existing tutorial

The skill's default mode writes a new tutorial from scratch. **Enriching mode** does the opposite: it operates on an existing academy tutorial, adds material that closes a known gap, and updates the file in place. No new file. No new frontmatter date. No new partNumber.

Use this mode when:

- An existing tutorial has a section that was promised but never delivered (e.g. *"Parts 2–4 used `index`, `detail`, `dashboard`, and `custom`"* but `dashboard` is never actually shown).
- An existing tutorial needs a worked example added (e.g. a side-by-side Vue/Manifest comparison) but the surrounding structure stays.
- A standard reference is added that should slot into many tutorials (e.g. an updated component cheatsheet) — though usually that lives in the skill's references, not in the tutorial.

Don't use this mode to:
- Add a brand-new part to a series — that's a new tutorial, use default mode.
- Rewrite a tutorial significantly — at that point the existing file's `date` is misleading. Either ship a new tutorial that supersedes the old (link with `:::warning`), or accept the rewrite is large enough that the old file's authorship and date no longer reflect reality.
- Translate a tutorial — that's a separate convention (Docusaurus i18n `i18n/<locale>/...`), not an enrichment.

---

## The enrichment workflow (parallel to the main workflow)

### Step 0 (shared) — detect mode

The invocation phrase signals mode:

| Phrase pattern | Mode |
|---|---|
| *"Write a tutorial about X"* / *"Schrijf een tutorial over Y"* | New |
| *"Add a part to the build-an-app-tutorial series"* / *"Tutorial 7 for hydra series"* | New (series part) |
| *"Enrich the build-an-app-tutorial Part 5 with dashboards"* / *"Add a section about X to tutorial Y"* / *"Extend Part 2 with..."* | Enrichment |
| *"Update the WOO tutorial to cover Z"* | Enrichment |

When ambiguous, ask: *"New tutorial or enrichment of an existing one?"*

### Step 1-E — Ask three questions

Compact, three questions only (the main workflow's five aren't needed):

1. **Which tutorial?** Path to the existing file: `conduction-website/academy/YYYY-MM-DD-<slug>/index.mdx`. If the user named the part loosely ("Part 5 of build-an-app-tutorial"), the skill resolves it by listing `academy/*build-an-app-tutorial-tutorial-5*` and confirming.
2. **What's the enrichment scope?** One or two sentences describing what's being added. *"A new section on dashboards with Vue/Manifest Tabs."* *"Retrofit Tabs onto the actionToggles example."*
3. **What should the reader be able to do after the enrichment that they couldn't before?** This is the new outcome the enrichment adds. It will become a new `<Outcome>` line in the existing `<Outcomes>` block.

Optionally also ask: the rough length of the addition (in minutes — drives the `durationMinutes` bump and the section's depth).

### Step 2-E — Read the existing tutorial in full + identify the insertion point

Read the entire existing `index.mdx`. Identify:

- **The exact insertion point.** A line number, or "after `## Section N: ...` and before `## Section N+1: ...`". Be specific — the skill will use this to Edit, not Write.
- **The existing structure** (which sections exist, what numbering, what tone).
- **Cross-references** to other tutorials that the enrichment should preserve.
- **The gap precisely.** Quote the line (if any) that promises material the tutorial never delivers. Or name the missing example.
- **Existing components imported.** The enrichment uses what's already imported; new component imports go into the existing import block, not a second one.

### Step 3-E — Component spar (smaller)

What's new in the enrichment? Common cases:

- **`<Tabs>` + `<TabItem>`** — for side-by-side comparisons (Vue vs Manifest, before vs after). If not already imported, add to the imports block.
- **`<HexCard>` grids** — for grouping related concepts the enrichment introduces.
- **`<Details>`** — for hint/answer pairs in a quiz the enrichment adds.

If the enrichment introduces a new import, propose where it slots into the existing imports block.

### Step 4-E — Outline the additions

Show the writer the planned shape of the additions as a short list:

> *I'll add:*
> - *One new `<Outcome>` line: "..."*
> - *A new `## 5b. Dashboard pages` section inserted between `## 5. Other page types` and `## 6. The _note rule on type:'custom'`.*
> - *The section has 4 sub-headings: definition, the widgetDef vocabulary, a worked DeskDesk example, and a Tabs comparison of Vue vs Manifest for each widget.*
> - *Bump `durationMinutes` 30 → 40.*

Wait for the writer to confirm or adjust. Then move to drafting.

### Step 5-E — Draft each insertion as a unit

Tutorials enrich cleanly in 1–3 chunks. For each chunk:

- Show the chunk in isolation
- Mark exactly where it will be inserted (anchor before / anchor after)
- Spar on content, then move on

Different from full-tutorial drafting: you're writing inserts, not a whole arc. The Outcomes/Prerequisites/Close are already there. Don't restructure them; just slot the new material in.

### Step 6-E — Style sweep (same as default)

Run `style-sweep.md`. The enrichment is held to the same voice + tutorial-specific tells as a new tutorial. Plus one extra check:

**Stitch check.** Read the enrichment in context with the section before and after it. Does the transition read naturally? If the section before says *"that's all there is to know about X"* and your enrichment is also about X, fix the framing. Don't leave the reader wondering why the tutorial said it was done and then kept going.

### Step 7-E — Edit the file (don't Write)

Use the `Edit` tool, not `Write`. Apply each insertion as a single Edit.

Frontmatter changes:
- **`durationMinutes`** — bump if the enrichment adds real time. Be honest. A 5-minute insertion bumps a 20-minute tutorial to 25.
- **`date`** — leave alone. The file's original authorship date stays.
- **`slug`** — leave alone. URL doesn't change.
- **`tags`** — add if the enrichment introduces a topic the existing tags don't capture. Don't pad.
- **`apps`** — add if the enrichment touches a new app.
- **`series` / `partNumber`** — never change for an enrichment. Those belong to the original publication.

**Don't update `<NextSteps>`** unless the enrichment changes what the natural next read is. Usually it doesn't.

**Don't flag the writer about updating the previous part's `<NextSteps>`.** Enrichments don't add new parts; the series cross-link graph stays the same.

### Step 8-E — Quality check

`npm start` in the docs-site repo. Visit the enriched tutorial and confirm:
- The new section renders with the right components
- Tabs (if used) switch correctly
- Code blocks have the right language tag and copy-paste
- Cross-references resolve

### Step 9-E — Reflect on the conversation

Same as default mode. Especially watch for:

- **New component patterns** the enrichment used that other tutorials would benefit from
- **Series gaps** other parts might have (e.g. "Part 2 mentions dashboards too but doesn't show them either")
- **Whether the gap pattern repeats** — if you find one promised-but-missing section, file the others as Step 9 follow-ups for the writer to triage

---

## Common enrichment patterns

### Pattern A — Adding a missing worked example

The tutorial says *"you can also do X"* but never shows it. Add a section that shows it.

- Insert as a sub-section of the section that mentioned X, OR as a new top-level section if X is substantial
- Use the same level of detail as adjacent examples
- If the enrichment is substantially deeper than adjacent examples, bump durationMinutes

### Pattern B — Adding side-by-side comparison

The tutorial shows approach Y but not the alternative. Add Tabs comparing Y to Z.

- Import `Tabs` and `TabItem` if not already imported
- Group the comparison with `<Tabs groupId="approach">` so the choice is sticky across pages
- Two TabItems per comparison: the manifest approach and the Vue-only approach
- Real code on both sides — if the Vue side is "sketchy", note that explicitly (don't pretend it's runnable when it isn't)

### Pattern C — Refreshing a stale reference

The tutorial points at a CLI command, library version, or URL that has changed.

- Update the reference + add a `:::tip Updated YYYY-MM-DD` admonition naming what changed
- If the change cascades (other tutorials cite the same thing), file Step 9 follow-ups
- This pattern often surfaces multiple tutorials needing the same touch; do them in one session if the scope allows

### Pattern D — Adding `<Outcomes>` / `<Prerequisites>` to a too-bare tutorial

An older tutorial (or one that drifted) lacks the standard blocks. Add them.

- Read the tutorial body to derive what the outcomes actually are (don't make them up)
- Prerequisites: list what the body assumes
- Bump durationMinutes only if the additions themselves add work (they shouldn't — they're metadata)

---

## When NOT to enrich

Some signals that the right answer is a new tutorial, not an enrichment:

- The addition is longer than the existing tutorial.
- The addition changes the tutorial's premise (e.g. originally "use approach Y" → enrichment proposes Z is better).
- The addition would force a frontmatter `title` change.
- The original tutorial is a series part and the addition is itself a discrete part's worth of material.

In these cases, ship a new tutorial. Cross-link the old one with a `:::tip See also` (or `:::warning Superseded` if the old approach is now wrong).
