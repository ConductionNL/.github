# Structure — the canonical 7-block tutorial shape

Every Conduction academy tutorial follows this shape. The 24 existing tutorials prove it works. Deviate only with a reason you can defend in Step 9 reflection.

## The seven blocks

1. **Imports** + optional `:::tip Recommended first` admonitions
2. **Opening paragraph** (direct, 2-4 sentences) followed by `{/* truncate */}`
3. **`<Outcomes>`** — the contract
4. **`<Prerequisites>`** — what you need before starting
5. **Numbered steps** (`## Step 1`, `## Step 2`, ...)
6. **Closing sections** — "What you get", "Test yourself" (optional), "Where to go from here"
7. **`<NextSteps>`** with prev/next series links + cross-links, optional `<ContactCta>`

## Block 1 — Imports + recommended-first admonitions

The imports block is fixed. Include only the components the tutorial actually uses.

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
import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';
import Details from '@theme/Details';
```

Drop unused imports; the linter flags them.

If the tutorial has hard prerequisites in other academy tutorials, add `:::tip Recommended first` admonitions immediately after the imports:

```mdx
:::tip Recommended first — the OpenSpec tutorial series
Hydra runs on OpenSpec changes. If you're not yet familiar with terms like **spec**,
**change**, **requirement** and **scenario**, take the OpenSpec tutorial series first.
:::
```

One admonition per genuine prerequisite. Don't pad.

## Block 2 — Opening paragraph

Two to four sentences. The first sentence names what the reader will build, learn, or have done at the end. The rest gives context — who it's for, why it matters, what assumes prior knowledge.

**Good (direct, names the outcome):**

> A 30-minute tutorial that takes you from a fresh Nextcloud install to a published app. Schemas, registers, and an OpenConnector flow.

**Good (with audience signal):**

> Every other tutorial in this academy needs a working Nextcloud. This is the fastest route: a few commands and you run the official Nextcloud locally on your laptop, identical to production. **You do not need to be a programmer** — if you can install an app and copy and paste text, you will get through this.

**Bad (throat-clearing):**

> In this tutorial we will look at how to set up a Nextcloud environment for development purposes.

End the opening with `{/* truncate */}`. Everything before is the academy-list teaser; everything after is the full body.

## Block 3 — `<Outcomes>` (required)

The contract with the reader. Three to five bullets.

```mdx
<Outcomes title="What you'll learn">
  <Outcome>How to import the canonical Woo register into OpenRegister.</Outcome>
  <Outcome>How to add ten schemas, one per Woo information category.</Outcome>
  <Outcome>How to set up a working starting point for creating publications and attaching files.</Outcome>
</Outcomes>
```

Variations on the title:
- `"What you'll learn"` (the default; works for most tutorials)
- `"What you'll learn in this part"` (for series parts)
- `"What you'll have at the end of Part 0"` (orientation parts)
- `"What you'll have built"` (when the tutorial produces a deliverable)

Rules for each `<Outcome>`:
- Start with "How to...", "An understanding of...", "A clear picture of...", "A working...".
- Each outcome maps to something the reader can demonstrate after finishing.
- Concrete and verifiable. Not "improved understanding of microservices" — instead "an understanding of how Hydra's four container personas hand off work".
- Three is the floor (otherwise the tutorial is trivial). Five is the ceiling (otherwise the tutorial is too big — split it).

## Block 4 — `<Prerequisites>` (required)

What the reader needs to have before starting. Two to four items.

```mdx
<Prerequisites title="What you need">
  <PrerequisiteItem>A running Nextcloud with OpenRegister installed. If you do not have that yet, first follow Run Nextcloud locally with Docker.</PrerequisiteItem>
  <PrerequisiteItem>A user with admin rights, or a user allowed to create registers.</PrerequisiteItem>
  <PrerequisiteItem><code>curl</code> or a comparable HTTP client.</PrerequisiteItem>
</Prerequisites>
```

Each `<PrerequisiteItem>` is something the reader can verify in under a minute. Three types:

1. **A working system state** — "Nextcloud running locally", "OpenRegister installed". Link to the tutorial that gets the reader there.
2. **A tool the reader has installed** — `curl`, `docker`, `node`, the Claude Code CLI.
3. **A piece of prior knowledge** — "comfortable with Git basics". Only use this when the knowledge is genuinely required; cite a specific reference (a doc, a tutorial) so the reader can self-assess.

Don't list "basic familiarity with X" as a prerequisite without saying how the reader knows they have it. Vague prerequisites are a tell that the writer hasn't really thought about who the tutorial is for.

After Prerequisites, often a one-line note about the dev environment used in examples:

> In the examples we use the local dev environment at `http://localhost:8080` with `admin:admin`. Replace those with your own host and credentials.

## Block 5 — Numbered steps

The spine of the tutorial. Each step is a `## Step N: ...` heading or `## Step N — ...` (both conventions exist).

Each step:

1. **A short opening line** that says what the step accomplishes. Not "we will now look at...". State the action.
2. **The commands** in code blocks. Real commands, real paths. Placeholders only when explicitly explained.
3. **Expected output or verification.** The reader must be able to check that the step worked. File exists, command output, screen state.
4. **Optional callouts** (`<HexCard>`, `:::tip`, `:::warning`, `<Details>`) for explanatory context that would interrupt the flow if inline.

Use `### Sub-headings` inside a step when it has 2+ distinct sub-actions (e.g. "### What is Docker?" before "### Install Docker"). Don't over-nest — three levels deep (`### `) is the ceiling.

Number every step in order. Don't skip numbers. If you have a "Step 0" for orientation/setup, that's fine — many series use that convention.

### What a step is NOT

- A paragraph of context without action.
- A "we'll come back to this" placeholder.
- An aspirational statement of what should happen ("the app should now work").

If a "step" has no command and no verification, it's not a step — it's an aside. Move it inline or into a `<Details>` block.

## Block 6 — Closing sections

After the last numbered step, one or more of the following sections. Pick what fits.

### `## What you get` (often)

Names the deliverable. One paragraph or a short bulleted list. Useful when the tutorial built something the reader will want to refer to later.

### `## Test yourself` (sometimes — useful for conceptual tutorials)

Two to four quiz questions, each with `<Details>` hint and answer:

```mdx
**Question 1:** Why does Hydra use four separate container personas instead of one big agent?

<Details summary="Hint">
  Think about what each persona has access to and what they don't.
</Details>

<Details summary="Answer">
  Separation of concerns: the builder never sees the review, the reviewers never see the spec, the applier has no write access. A mistake in one stage cannot cascade.
</Details>
```

Two to four questions; more becomes a quiz, not a tutorial. Questions test understanding, not memorisation.

### `## Stopping and starting` / `## Cleanup` (often, for setup tutorials)

How to undo what the tutorial built. Even brief — `docker compose down` for a Docker tutorial.

### `## Troubleshooting` (sometimes — when there are known issues)

Use the `<Troubleshooting>` + `<TroubleshootingItem>` components:

```mdx
<Troubleshooting>
  <TroubleshootingItem problem="docker compose up fails with port 80 already in use">
    Another service is bound to port 80. Either stop it (often the local web server) or change the port mapping in <code>docker-compose.yml</code> to <code>8081:80</code>.
  </TroubleshootingItem>
</Troubleshooting>
```

### `## Where to go from here` (almost always)

A short paragraph naming the natural next move, followed by `<NextSteps>`.

## Block 7 — `<NextSteps>` (almost always)

```mdx
<NextSteps>
  <NextStep
    title="Part 2 — The three pipelines"
    href="/academy/hydra-tutorial-2-drie-pipelines"
    summary="How build, review, and security run as three sequential pipelines, and what each one is allowed to do."
  />
  <NextStep
    title="OpenSpec tutorial series"
    href="/academy/openspec-tutorial-1-wat-is-openspec"
    summary="Hydra runs on OpenSpec proposals. The OpenSpec series is the natural companion read."
  />
</NextSteps>
```

One to three `<NextStep>` items. Series parts always point to the next part (if it exists) plus 1–2 cross-links to related tutorials. Standalone tutorials point to the natural next tutorial or to related series.

Don't pad. A weak `<NextStep>` link signals the tutorial doesn't actually connect to the rest of academy.

## Optional `<ContactCta>`

When the tutorial leaves the reader with a question that a real conversation could answer — typically setup/install tutorials or tutorials about complex apps — close with `<ContactCta>`:

```mdx
<ContactCta
  heading="Stuck?"
  subheading="Bring the error message to a Conduction partner, get unstuck in minutes."
  ctaText="Find a partner"
/>
```

Don't fake a CTA. If the answer is "read the docs and try again", omit.

---

## Why this structure and not another

Tutorials are read by people with a task to complete. The seven-block structure is optimised for that:

- **Outcomes up front** = the reader can decide in 10 seconds whether this is the right tutorial.
- **Prerequisites up front** = the reader doesn't get halfway in before discovering they're missing something.
- **Numbered steps with verifiable output** = the reader can resume after lunch without losing the thread.
- **Test yourself + Next steps at the end** = the reader knows when they're done and where to go.

Skipping any block costs the reader time. Don't skip.
