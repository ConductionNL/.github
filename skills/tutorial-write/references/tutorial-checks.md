# Tutorial-specific checks · post-draft

The **voice sweep lives in the `writing` skill**, not here. Run
`.claude/skills/writing/references/ai-tells.md` in full first: em-dashes, banned words,
filler, hedging, transitions, sentence case, the logo-swap test and the
"what did I decide here" question all come from there.

This file carries only what is specific to tutorials. Run it after the voice sweep.

---

## 1 · Verifiable-step check

For every numbered step, ask: **can the reader confirm this step worked before moving to
the next one?**

The check has to be concrete:

- a file exists at a known path
- a command produces specific output
- a screen shows a specific element
- an HTTP response has a specific status

If a step does not end with a verifiable result, either add the verification (a
`curl ... | grep`, an expected output, a described screen state) or merge the step into the
next one, where the verification naturally lives.

**Bad:** "Now the app should be running."
**Good:** "Visit `http://localhost:8080/apps/openregister`. You should see the OpenRegister
dashboard with the message 'No registers yet'."

## 2 · Honest-duration check

`durationMinutes` must match the time a real reader takes.

Calibration: read through the tutorial with a stopwatch. Do not skip steps. Do not assume
the reader already has something installed when the prerequisites do not list it.

If the tutorial says 10 minutes and a careful read suggests 25, fix the duration.
Aspirational durations break trust on the *second* tutorial, when the reader stops believing
any Conduction promise about time.

## 3 · Aspirational-language sweep

Words that signal the writer is describing the future rather than the present:

- *will be* / *should be* / *is going to*, in step descriptions
- *soon* / *coming up* / *in a future part*, without a date
- *you might want to*, instead of *you can*
- *we will explore* / *we will look at*, instead of the action itself

Tutorials describe what to do **now**.

## 4 · Vague-prerequisite sweep

Search `<Prerequisites>` for items that do not say how the reader verifies them.

**Vague:** "Basic familiarity with REST APIs."
**Specific:** "Comfortable making HTTP requests with `curl` and reading JSON responses. If
you have made a `curl -X POST` request with a JSON body, you are set."

Every prerequisite should be checkable in under a minute.

## 5 · Missing-imports check

If the tutorial uses a component, the import must be present. If it imports a component, it
must be used at least once. Both directions.

```bash
grep -c '<Outcomes' index.mdx      # should match the import
grep -c '<Prerequisites' index.mdx # should match the import
```

The Docusaurus linter catches unused imports at build time. Cleaner to fix in the draft.

## 6 · Cross-link resolution

Every `/academy/<slug>` link must resolve to an existing tutorial.

```bash
cd conduction-website
for slug in $(grep -oE '/academy/[a-z0-9-]+' academy/<your-date>-<slug>/index.mdx \
              | sed 's|/academy/||' | sort -u); do
  ls academy/ | grep -q "$slug" || echo "BROKEN: $slug"
done
```

A broken cross-link signals a stale tutorial or a typo. Fix before shipping.

## 7 · Frontmatter completeness

Required, per [frontmatter.md](frontmatter.md): `slug`, `title`, `contentType: tutorial`,
`authors: [conduction]`, `date` (YYYY-MM-DD), `summary` (one sentence, 150 to 300
characters), `tags` (3 to 6, capitalised), `durationMinutes` (honest integer).

Series tutorials also require `series` and `partNumber`. Optional: `apps` (lowercase slugs).

## 8 · Series consistency

If `series:` is set, confirm:

- the series slug matches the existing parts, no typos
- `partNumber` is `max(existing) + 1`
- the title follows the series convention
- the previous part's `<NextSteps>` gets updated, and flag it for the writer

## 9 · Code-block sanity

For every code block:

- commands run as-is on the stated OS and shell
- paths are real, not `<your-path>` without explanation
- credentials are placeholders (`admin:admin` for local dev, never real ones)
- URLs resolve, and repository links point at **GitHub**, which is the only host we publish
  to

## 10 · Run-through

Read the whole tutorial as a reader who has never seen it. Stop at every step and ask:

1. Do I know what to do?
2. Do I know how to verify it worked?
3. Do I know why I am doing this?

Any "no" means the step needs a sentence or a verification.

## 11 · The close

Rule 0 from the `writing` skill, in tutorial form: the tutorial ends with `<NextSteps>`
naming the natural next 1 to 3 tutorials. Not with a summary of what the reader just did,
and not with a marketing pitch.

Delete the final block and check whether the reader lost a direction or a recap.

## 12 · Final read

Read aloud. It should sound like a calm colleague walking someone through a procedure. Not
a marketing page, not an opinion piece, not a procurement document. If the rhythm drifts
into one of those, rewrite.
