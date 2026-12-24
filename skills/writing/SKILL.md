---
name: writing
description: "The shared Conduction writing engine. Carries the tone of voice, the persona layer, the rhetorical moves and the AI-tell sweep, so every other writing skill consumes one set of rules instead of keeping its own copy. Two modes. WRITE drafts or rewrites text in the Conduction voice as a named person. REVIEW audits existing text for AI-sounding prose and returns findings with a concrete rewrite. Works on websites, blogs, documentation, tutorials, code strings and in-app walkthroughs. Consumed by blog-write, tutorial-write, sync-docs and journeydoc-add-story. Trigger on 'write X', 'rewrite this copy', 'does this sound like AI', 'check this page for AI tells', 'audit our docs voice', 'schrijf X', 'klinkt dit als AI'."
---

# writing

The one place the Conduction voice lives. Every other writing skill loads this one instead of carrying its own rules.

Two modes:

| Mode | You are | Trigger |
|---|---|---|
| **WRITE** | drafting new text, or rewriting text someone gave you | "write", "draft", "rewrite", "schrijf" |
| **REVIEW** | auditing text that already exists and reporting what is wrong with it | "check", "audit", "does this sound like AI", "klinkt dit als AI" |

If the request is ambiguous, ask which one. Do not silently draft when someone asked for an audit.

## The two layers

Every piece of Conduction text has two layers, and both must be loaded before you write a word.

| Layer | Where | What it decides |
|---|---|---|
| **Voice** | [references/voice.md](references/voice.md) | How Conduction sounds. Applies to everything, always. Non-negotiable. |
| **Persona** | [references/personas.md](references/personas.md) | Who is speaking. Colours the voice. **Must be asked, never assumed.** |

The voice is the company. The persona is the human on the byline. A piece with a voice and no persona reads like a brochure. A piece with a persona and no voice reads like a stranger wandered onto the site.

### Always ask who is writing

Before drafting anything with a byline, ask:

> Who is writing this?

Offer the roster from [references/personas.md](references/personas.md). Do not default to `conduction` because it is easiest, and do not default to `ruben` because he is the only named persona. A tutorial genuinely is corporate. A blog genuinely is not. Ask, then load the matching persona section.

**Exception, and only this one:** in REVIEW mode you do not ask, you *infer* the persona from the byline already on the text, and you flag it when there is no byline and the surface needs one.

## The hard rules

These sit above every other rule in this skill. A draft that breaks one of them is not finished, no matter how good the prose is.

### Rule 0 · Close on an action

**Every piece ends with what the reader does next.** Not with a summary of what they just read.

This is the single most common failure across all our surfaces. A blog that closes by restating its thesis, a tutorial that closes with "and that's how it works", a walkthrough step that closes with "you can reopen this anytime": all three wasted the one line the reader is most likely to act on.

| Surface | The close |
|---|---|
| Blog | A thing the reader can start on Monday. |
| Tutorial | `<NextSteps>` with the natural next 1 to 3 tutorials. |
| Docs page | The next task, or the page that follows. |
| Website section | The CTA pair (`Install from the Nextcloud app store` / `Request a demo from a partner`). |
| Walkthrough step | The thing to click, or the thing to build next. |
| Code comment | Not applicable. Comments explain, they do not sell. |

The test: **delete your last paragraph. Did the reader lose an instruction, or a recap?** If it was a recap, the paragraph was a bow. Cut it and write the instruction instead.

Cynicism without direction does not count. The piece always ends in *you can and should fix this*. Frustration is fuel, never destination.

### Rule 1 · Somebody decided something

Good copy has a person in it who made a call. This claim over that one. This objection answered first. That proof cut.

Before you show any draft, answer one question in your own head: **what did I decide here?** If the honest answer is "nothing, I covered the topic", the draft is the average of everything already written about it, and it will read that way. Go back and take a position.

This rule explains most of the others. See [references/ai-tells.md](references/ai-tells.md) §9.

### Rule 2 · The logo-swap test

Swap "Conduction" for a competitor's name and swap our product names for theirs. **Does the text still work?** If yes, there is no voice in it to swap, and the piece is doing nothing for us that a generic vendor page would not do.

Run this on every piece of product and website copy before shipping. See [references/ai-tells.md](references/ai-tells.md) §8.

## Reference map

Load what the job needs. Do not load everything for a two-line rewrite.

| File | Load when |
|---|---|
| [references/voice.md](references/voice.md) | **Always.** The eight rules, banned words, three registers, rewrite recipes. |
| [references/personas.md](references/personas.md) | **Always.** Who is speaking, and what a persona may override. |
| [references/ai-tells.md](references/ai-tells.md) | **Always, at the end.** The full sweep. Nine sections. |
| [references/moves.md](references/moves.md) | Opinion writing only. Blogs, columns, guest pieces. Not for docs. |
| [references/surfaces.md](references/surfaces.md) | Whenever the surface is not a blog. Per-surface calibration and the input adapters for REVIEW. |

## WRITE mode

1. **Ask the persona.** See above. Non-skippable.
2. **Load voice.md.** Always. Load moves.md only if this is opinion writing.
3. **Load the surface section** from surfaces.md.
4. **Draft.** Spar section by section with the writer where the calling skill defines breakpoints. Do not deliver one finished block and ask for a verdict.
5. **Sweep.** Run every section of ai-tells.md against the draft. Fix every hit.
6. **Answer Rule 1.** What did I decide here? Write the answer down for yourself. If it is empty, rewrite.
7. **Check Rule 0.** Delete the last paragraph and see whether an instruction went missing.
8. **Run the logo-swap test** if this is product or website copy.

## REVIEW mode

You are auditing text you did not write. The output is findings, not a rewrite of the whole thing, unless the caller asks for the rewrite too.

### Step 1 · Get the text

Use the adapter for the surface. Full details in [references/surfaces.md](references/surfaces.md).

| Input | How to get the text |
|---|---|
| A URL | `WebFetch`. Audit the rendered prose, not the markup. |
| Markdown / MDX files | Read directly. Skip frontmatter, code blocks and import lines. |
| Code | User-facing strings only: `t()` / `n()` calls, `l10n/*.json` values, JSDoc and PHPDoc prose. **Not** identifiers, not log lines. |
| Documentation site | The `.md` / `.mdx` sources, not the built HTML. |
| App walkthrough | The manifest's `walkthrough.tours[].steps[]`. Audit `title`, `body` and `task`. |

### Step 2 · Run the sweep

Every section of [references/ai-tells.md](references/ai-tells.md), plus voice.md's eight rules and banned-words list.

### Step 3 · Report

One row per finding. Never a prose essay about the text.

```
| # | Where | Rule | Found | Rewrite |
|---|-------|------|-------|---------|
| 1 | steps[0].body | voice §8 no em-dash | "the app builder — we'll create" | "the app builder. We'll create" |
```

- **Where** is precise enough to edit from. A JSON path, a line number, a heading.
- **Rule** cites the file and section, so the writer can go read it.
- **Found** quotes the actual text. Never paraphrase a finding.
- **Rewrite** is a real replacement, not advice. "Consider tightening this" is not a finding, it is a shrug.

### Step 4 · The two verdicts

After the table, answer both in one line each:

1. **Logo-swap:** does this text survive having our name swapped out? If yes, that is the headline finding and it outranks every em-dash in the table.
2. **Who decided:** name the call the writer made. If you cannot find one, say so plainly. That is the most expensive finding on the page.

## Severity

| Level | Meaning |
|---|---|
| 🔴 | Breaks a hard rule (Rule 0, 1, 2) or a voice rule. Fix before ship. |
| 🟡 | An AI tell. Fix unless the writer defends it deliberately. |
| 🟢 | A calibration note. The writer's call. |

## Voice version

This skill is **canonical** for the Conduction voice. The published page at
https://identity.conduction.nl/identity/voice.html is the human-readable mirror
and says so in its own footer.

```
VOICE-VERSION: 2.0.0
```

The same marker lives in `design-system/preview/identity/voice.html`. **If the two
disagree, this skill wins, and the mismatch is a finding**: report it and offer to
open a PR against `design-system` to resync. Two copies of a grammar drift silently
otherwise, and a rule nobody executes is not a rule.

## What this skill does not do

- It does not know your frontmatter. That belongs to the calling skill.
- It does not know your MDX components. That belongs to the calling skill.
- It does not pick your target file or your target site. The caller does.
- It does not write specs, commit messages or code. Those have their own conventions.
