# Surfaces · calibration and input adapters

```
VOICE-VERSION: 2.0.0
```

The voice is the same everywhere. What changes is the persona, whether the editorial moves
apply, and what "close on an action" means.

---

## The matrix

| Surface | Persona | [moves.md](moves.md)? | Rule 0 close | Register |
|---|---|---|---|---|
| Blog, column, opinion | `ruben` or another named persona | **Yes** | An action the reader starts Monday | Opinionated |
| Academy tutorial | `conduction` | No | `<NextSteps>`, next 1 to 3 tutorials | Instructional |
| App documentation | `conduction` | No | The next task or page | Instructional |
| Website, product page | `conduction` | No | The CTA pair | Business-owner direct |
| In-app walkthrough | `conduction` | No | The thing to click or build next | Second person, imperative |
| User-facing code strings | `conduction` | No | Not applicable per string | Terse, imperative |
| Release notes | `conduction` | No | What to do with the release | Factual |
| App-store description | `conduction` | No | Install CTA | Business-owner direct |

Two surfaces deserve extra attention because generic vendor prose hides there most
comfortably: **product pages** and **app-store descriptions**. Run the logo-swap test
([ai-tells.md](ai-tells.md) §8) on both, every time.

---

## Blog, column, opinion

The only surface that loads [moves.md](moves.md). Named persona, always. Full Escalation Arc
for long pieces.

The calling skill (`blog-write`) owns frontmatter, target site and MDX components. This skill
owns the prose.

---

## Academy tutorial and app documentation

The reader arrived with a task and leaves having done it. That changes every move:

- **No provocative thesis hook.** Open with what the reader will have built.
- **No persona moves.** No honesty pivot, no responsibility flip, no metaphor.
- **Every step ends with runnable output.** A step that produces no verifiable result (a
  file exists, a command printed something, the screen shows X) is incomplete.
- **Honest durations.** A stated duration is a promise. Aspirational durations are a tell.
- **No "simply".** See [ai-tells.md](ai-tells.md) §3. *"Simply click Apps"* is longer than
  *"Click Apps"* and quietly tells a stuck reader their problem is easy.

The calling skill (`tutorial-write`, `journeydoc-add-story`, `sync-docs`) owns structure,
components and frontmatter.

---

## Website and product pages

Read [voice.md](voice.md) "Product pages, write for the business owner" in full. The three
rules there (their vocabulary not ours, every example proves added value, ground every scene
in shipped functionality) are load-bearing and specific.

Platform internals stay out of body copy. A platform name is allowed in exactly one place:
the CTA label linking to that app's page.

---

## In-app walkthroughs

Walkthrough steps are the shortest text we ship and the most-read. A tour runs on first
visit, so it is frequently the very first Conduction prose a user ever sees.

### Where they live

An app's manifest, under `walkthrough.tours[].steps[]`. Audit these keys:

| Key | What it is | Voice notes |
|---|---|---|
| `title` | Step heading, optional | Sentence case. Under 6 words. |
| `body` | The explanation | One or two sentences. Under 16 words each. No em-dashes. |
| `task` | The literal thing to do | Imperative, starts with a verb. *"Click Apps in the menu."* |

### Rules specific to this surface

1. **Every step names an action.** That is what a walkthrough is. A step whose `body`
   explains without asking for anything has no reason to exist as a step.
2. **The final step is the one that breaks Rule 0 most often.** The temptation is to close
   with reassurance (*"you can reopen this tour anytime"*). That is a bow. Close on what the
   reader builds next, and put the reopen hint earlier or in the UI itself.
3. **No praise for the user.** *"Nicely done"*, *"Great job"*, *"You're all set"* is chrome,
   not voice. State what now exists and what to do with it.
4. **`body` and `task` must not restate each other.** If `task` says "Click Apps", `body`
   says why Apps matters, not "click Apps in the menu".
5. **Second person throughout.** Voice rule 1.

---

## User-facing strings in code

**Audit only what a user reads.** Everything else is out of scope and flagging it is noise.

| In scope | Out of scope |
|---|---|
| `t('appid', '...')` and `n('appid', ...)` arguments | Variable and function names |
| `l10n/*.json` values | Log messages and exception messages for developers |
| Vue template literal text nodes | Test fixtures and test names |
| `aria-label`, `title`, `placeholder`, `alt` | Code comments explaining implementation |
| JSDoc and PHPDoc **prose** for public APIs | JSDoc `@param` type annotations |
| Manifest `title` / `description` / `body` / `task` | JSON keys, schema property names |

Extra rules:

- **Accessibility strings are text too.** An `aria-label` is read aloud to somebody. It gets
  the voice, and it gets the sweep.
- **Never rewrite a string without checking l10n.** A changed source string orphans every
  translation of it. Say so in the finding, and count the affected locales.
- **Never touch an identifier.** Renaming an app id or a schema key is a runtime lookup
  change, not a copy change. Out of scope for this skill, always.

---

## REVIEW input adapters

How to get the text, per input type.

### A URL

`WebFetch` it. Audit the rendered prose, not the markup.

Skip: navigation labels, cookie banners, footer legal text, third-party embeds. Audit:
headings, body copy, CTA labels, card text, hero copy.

For a multi-page site, ask which pages, or audit the homepage plus the product pages and say
that is what you did. **Never claim site-wide coverage from a single page fetch.**

### Markdown and MDX files

Read directly. Strip before auditing:

- frontmatter (between `---` fences)
- fenced code blocks and inline code
- `import` / `export` lines in MDX
- URLs inside link targets, though **link text is in scope** and often carries a tell

### A documentation site

Audit the `.md` / `.mdx` **sources**, not the built HTML. A check that reads the built output
cannot tell you which file to edit, and the build may lag the source.

### Code

Extract per the table above. Grep for `t(`, `n(`, `aria-label`, `placeholder`, `title=` and
read `l10n/en.json` values wholesale.

### An app walkthrough

Read the manifest, take `walkthrough.tours[].steps[]`, and audit `title`, `body` and `task`
per step. Report findings with the JSON path (`tours[0].steps[3].body`) so the writer can
edit straight from the table.

---

## Reporting scope honestly

Whatever you audited, say exactly that. "Ten of the ninety-one pages" is a useful finding.
"The website" when you read one page is a false one.

If a surface was skipped because it was out of reach (login-walled, not built, no local
copy), **list it as skipped**. A surface that was never checked looks exactly like a surface
that passed.
