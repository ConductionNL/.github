# Report-Out Message Template (Dutch, Slack)

The end-of-skill output. Short, scannable, Dutch, split across a Slack **main channel post** and a **thread reply**. The user pastes the main post into the channel, then opens its thread and pastes the reply.

## Structure — two blocks, always

**Block 1 — main channel post.** Carries the title + 1–3 theme lines + the business-legible issue-level roll-up. Nothing else.

```
Report-out
{theme-1}
{theme-2}

Issues aangeraakt;
https://conduction.atlassian.net/browse/{KEY}  {short title + (status, type) + one-line delta}
https://{host}/{owner}/{repo}/issues/{N}  {short title + status + one-line delta}
...
```

**Block 2 — thread reply under the main post.** Carries the code-level detail. Every PR appears
exactly **once**, in the `PR's:` list — there are no `Vandaag afgerond en gemerged` /
`Open PR's vandaag geopend` URL sections, and no `Report out:` heading. (Both were the pre-2026-07
shape; they duplicate every URL and Wilco strips them every time.)

```
Op {work-area-1}:
{optional 1-line bare plain-Dutch context blurb — no parentheses}
{accomplishment 1}
{accomplishment 2}
...
{optional forward-looking sub-note: "Ben nog bezig met X" — no blockers}

Voor / Op {work-area-2}:
{optional context blurb}
{accomplishments — one per line}

...

{N} PR review{s} ...             (omit unless reviews on OTHER people's PRs exist today)

PR's:                              (omit the entire section if no PRs touched today)

{status-emoji} https://github.com/{owner}/{repo}/pull/{N} — {short description}
...

Issues:                            (omit the entire section if no issues touched/commented/closed today — never write a "geen issues vandaag" stub)

{status-emoji} https://github.com/{owner}/{repo}/issues/{N} — {short description}
...

{optional FINAL_NOTE from Step 9}

Legenda: :large_green_circle: merged · :large_yellow_circle: open   (only render the symbols actually used in the message)
```

Both blocks ship as separate fenced markdown blocks in the skill's final output, clearly labelled `Main channel post` and `Thread reply` so the user knows what goes where.

## Title rule

- The main-post title is exactly `Report-out` — one line, plain text, no trailing colon, no emoji, no bold, no decorations.
- **Never append a date, day name, or "today"** to the title. Slack already stamps the post; the date, if load-bearing, belongs in the message body.
- No blank line before it (it IS the first line).

## Theme lines (main post)

Directly under the title, before the blank line and the `Issues aangeraakt;` header, emit **1–3 bare
theme lines** naming the day's headline work areas. No emoji, no URLs, no punctuation, no verbs —
these are labels, not sentences. The user renders them as Slack bullets after pasting.

```
Report-out
Portaliq
FTS hotfix release
```

- Derive them from the work-area sections in the thread reply, collapsed to their shortest honest label
  (`Portaliq`, `FTS hotfix release`, `Hydra CI`).
- 1–4 words each. A theme that needs a verb to make sense is a body line, not a theme line.
- Cap at 3. On a day with more work-areas than that, pick the ones a reader outside the team would
  recognise as the headline — not the ones with the most PRs.
- Omit entirely on a quiet day with a single work-area; the `Issues aangeraakt;` block carries it.

## Emoji rules

- Use Slack **shortcodes** in both blocks — never unicode circles. Slack renders shortcodes from its own emoji set with better contrast and accessibility hooks:
  - `:large_green_circle:` / `:large_yellow_circle:` — status marker on every `PR's:` and `Issues:` row
  - `:new:` — inline marker on any URL for an issue/PR created today (place it right after the URL, before the description)
- **The shortcode rule covers EVERY emoji on EVERY line of both Slack blocks** — list rows and the
  `Legenda:` line included, not just section headers. This has been corrected four times
  (2026-07-02, 2026-08-25, 2026-09-03, 2026-09-11), every time because unicode leaked out of a
  filled example below into the generated message. **The examples in this file are authoritative and
  are written in shortcode form. Copy them verbatim.** If you find yourself emitting `🟢` or `🟡` in
  a Slack block, you have copied from the wrong place.
- The unicode glyphs appear in exactly one place in this repo on purpose: the *Status emoji legend*
  reference tables below, which name the symbols. Never in emitted output.
- The Step 6 overview keeps its unicode emoji (🖥️ / 🟢 / 🟡 / 💬 / 🔎 / 📝 / 🆕) — that output is terminal-only, not Slack. Do **not** cross-contaminate the two.

## Section rules

- **`Issues aangeraakt;`** — main-post section header, ends with a semicolon, no emoji. One line per issue. Include Jira WOO-* URLs and Codeberg/GitHub issue URLs, one per line, followed by a short handle: title + `(status, type)` where relevant + a one-line delta of what happened today.
- **Roll sub-tasks up into their parent.** When a Jira sub-task and its parent were both touched today, list **only the parent**, and name the sub-task keys in the parent's delta (`sub-tasks 560/563/567 afgerond`). Listing both duplicates the same work at two levels and makes the main post scroll. A sub-task gets its own line only when its parent was NOT touched today, or when it is the day's headline in its own right (e.g. it shipped a customer-facing hotfix). Observed 2026-09-11: my draft listed WOO-556 plus its three sub-tasks 560/563/567; the user cut all three and kept the parent line that already named them.
- **`Reviews`** — only when the user submitted at least one review today on **someone else's PR**. Self-reviews (COMMENT event on own PR — see `reference_codeberg_self_approve_blocked`) are not reviews for this section's purpose. When it runs, use the single rolled-up form: `{N} PR review{s} uitgevoerd verspreid over {comma-separated unique repo names}` — singular `review` when N=1. No verdict tallies. No individual URLs. Place it as the last line before `PR's:`.
- **`Overig`** — only when there's real, non-list, non-trivial content worth surfacing (e.g. an incident, a decision, a heads-up for tomorrow). "Nothing to report" is not itself content — omit the header.
**Heading rules:**
- Heading is exactly `Report out:` — plain text, trailing colon. No emoji, no bold, no decorations, **no date, no day name**. Slack already shows the timestamp.
- One blank line between the heading and the first `Op X:` / `Voor X:` section header — the user expects breathing room.
- Slack is **not** Markdown; bold/emphasis markers like `*...*` and `**...**` should not be added by the skill — the user styles the text manually after pasting if they want.
- **No leading `- ` dashes** on any line. The user applies Slack's native bullet formatting after pasting; Markdown dashes appear as literal `-` characters and don't render as bullets.

**Body rules:**
- Group the day's work by **work-area** — one section per repo / project / theme — with an intro line like `Op {repo}:` or `Voor {org/repo}:`.
- Under each section header, optionally add a **bare context line** in plain Dutch (NOT wrapped in parentheses) explaining what this work-area / tool / skill is. One line, terse — aim for ≤ 12 words. Required when the section uses internal jargon (gate names, internal tool names like `woo-oas-sync`, skill names) without a plain-language hint. Example: `Academy-tutorials + repo-purpose docs voor onboarding nieuwe devs.`
- **Strict one accomplishment per line** in the body. Each line is a complete outcome ending in a period. Do NOT chain with `;` or `,` or `+ daarnaast`. Even tightly-coupled items (release → feature → PR shipping it) get separate lines — let Slack's vertical stacking do the grouping.
- **Compactness target: 8–15 words per body line, hard cap ~20 words.** Drop adverbs, drop "vervolgens / dezelfde dag / daarnaast" connectors, drop sub-clauses. The PR title in the list below carries the detail.
- **Lead each section with the highest-leverage / most meaningful work**, not the largest PR by code size. Meta-work (learnings consolidation, skill changes, doc updates, ADR-style decisions) goes BEFORE implementation PRs when both are present in the same section.
- **First-person singular `ik`**, not `we`. Wilco writes from "ik" — he is an IC reporting his own work, not summarising a team.
- **Include user-visible result URLs** when same-day work changed a customer-facing thing — e.g. `https://openwoo.conduction.nl` next to the PR description that restored the docs site. Inline within the body line is fine.
- **Optional forward-looking sub-note** at the END of a section when work continues — framed as future ("Ben nog bezig met …", "die rond ik morgen af"). Match the user's working schedule when referencing days (some users have non-standard work weeks — pull this from per-user memory if available).
- **No internal blockers** in the Slack body — no merge-conflict heads-ups, no "to do tomorrow", no analytical reasoning ("daarmee voorkomen we X"). The Slack report shares **outcomes**. Blockers belong in personal planning; reasoning belongs in the linked PR body.

**Link rules:**
- Paste the bare URL — Slack auto-unfurls it into a clickable preview.
- **Every PR / Issue URL line in the lists ends with ` — {short description}`** (em-dash + 3–10 words). Bare `🟢 <url>` lines without a description are not enough — the user wants to skim the list without clicking through. Use the PR/issue title trimmed to its essence (drop the conventional-commits `feat(scope):` prefix if it duplicates the body context above).
- Do NOT use Slack's `<URL|label>` link syntax — that markup does NOT render after copy-paste from chat into the Slack composer; it stays visible as raw `<...|...>` text.
- URL format per platform:
  - GitHub: `{emoji} https://github.com/{owner}/{repo}/pull/{N} — {description}` (or `/issues/{N}`)
  - GitLab: `{emoji} https://gitlab.com/{group}/{proj}/-/merge_requests/{N} — {description}` (or `/-/issues/{N}`) — self-hosted swaps host
  - Codeberg / Gitea / Forgejo: `{emoji} https://codeberg.org/{owner}/{repo}/pulls/{N} — {description}` (or `/issues/{N}`) — self-hosted swaps host
- Always say "PR" in Dutch text even when the link is a GitLab MR — keep wording consistent.
- **PR's: / Issues: lists below MUST use full URLs** — bare `repo#N` text does NOT auto-link in Slack, so the canonical clickable handle for every referenced item lives in these lists.
- Body lines MAY use `PR #N` shorthand IF the same item also appears as a full URL in the lists below — readers can click the list entry. Items referenced only in the body must be full URLs (branch links, third-party items, in-body PR refs that aren't in the user's own activity).

**Line style — keep it scannable:**
- High-level outcomes only. No detail-suffixes (no method counts, no "status update geplaatst", no PR-volume tallies).
- Detail belongs in the linked PRs/issues, not in the Slack message.
- One outcome per line. The user adds bullet formatting in Slack — the skill emits plain lines only.

**Reviews summary line (required when reviews exist):**
- When `{REVIEWED_PRS_TODAY}` is non-empty, the final summary section MUST include one consolidated line of the form: `{N} PR reviews uitgevoerd verspreid over {comma-separated unique repo names}`.
- Do NOT include verdict breakdowns (no `(N CHANGES_REQUESTED, M APPROVED)` tallies). Outcomes only.
- Do NOT list each reviewed PR by URL — keep the line single and roll the repo names up.
- This line is in addition to the 2–4 high-level summary lines, not counted against the max-6 limit.

## Link rules

- Every URL in both blocks is bare — Slack auto-unfurls. Never use Slack's `<URL|label>` syntax; it does not survive copy-paste from an external composer into Slack.
- Full URLs everywhere. Shorthand like `repo#N` or `WOO-123` does not auto-link in Slack and forces the reader to hunt.
- One space between the URL and the description handle after it (Slack tolerates 2+ spaces for visual alignment, but the skill emits a single space).

## No-dash rule

No leading `- ` bullet prefix anywhere in either block. The user applies Slack's native list formatting after pasting; Markdown dashes render as literal `-` characters in Slack, not as bullets. Every line is a plain line.

## Language

Dutch throughout, with English tokens mixed freely when they're the natural word ("sub tasks", "review", "PR", "openspec"). Do not force translation.
Two canonical sets — pick one per run and stay consistent within the message. Both have been validated by the user.

### Set A — circle pair (simpler)

| Emoji | Slack shortcode | Meaning | Dutch |
|-------|----------------|---------|-------|
| 🟢 | `:large_green_circle:` | Merged (today or earlier; "done") | merged / gemerged |
| 🟡 | `:large_yellow_circle:` | Open / not yet merged (awaiting review, blocked, draft — anything not-merged) | open |

Pair with: `Legenda: :large_green_circle: merged · :large_yellow_circle: open`

### Set B — three-state with "new today"

| Emoji | Slack shortcode | Meaning | Dutch |
|-------|----------------|---------|-------|
| ✅ | `:white_check_mark:` | Merged today (green) | gemerged |
| 🆕 | `:new:` | Newly opened today (regardless of review state) | nieuw |
| 🟠 | `:large_orange_circle:` | Open, not yet merged (any awaiting-review / blocked / draft state, opened before today) | open |

If a PR was opened today AND merged today, show ✅ alone (merged-today wins over new-today).

Pair with: `Legenda: :white_check_mark: merged · :new: nieuw vandaag · :large_orange_circle: open`

### Picking a set

- **Set A** is the default — simpler, two colors, no "opened today" distinction. Use for routine days, especially Style A messages.
- **Set B** when "opened today" is itself worth surfacing — e.g. a day where multiple new PRs were spun up alongside merges, and the reader benefits from seeing the spread.

### Rules for both sets

- One emoji per PR — never combine (no `🆕🟡`, no mixed sets within a single message).
- Do NOT mix in 🔵 / 🔴 / 📝 / other status indicators — those distinctions live inside the PR itself, not in the Slack summary.
- End the message with a one-line legend rendering only the emojis actually used. Drop a symbol from the legend if the message contains zero PRs of that state.

## Filled examples

Two example styles are valid — pick based on the day's shape. Style A is faster to scan and fits days with mostly-independent quick wins; Style B fits days where each work-area benefits from a short context blurb or where one section is the headline.

### Style A — compact theme bullets

For days with several distinct themes, each summarisable in one line. No section headers, no per-area context blurbs. Use when each theme reads cleanly as a single sentence.

This is a **real, user-approved message** (2026-09-11) — the exact text Wilco posted after editing the
skill's draft. Copy its shape and its shortcode spelling verbatim.

**Main channel post:**

```
Report-out
Portaliq
FTS hotfix release

Issues aangeraakt;
https://conduction.atlassian.net/browse/WOO-556  Portaliq functioneel testen (Actief, Taak) — sub-tasks 560/563/567 afgerond
https://conduction.atlassian.net/browse/WOO-571  Portaliq "open portal"-actie (Beoordelen, Subtaak) — PR #513/#519 gemerged
https://conduction.atlassian.net/browse/WOO-572  OpenCatalogi FTS-hotfix voor acato (Actief, Story) — PR #1482 open (review only)
https://conduction.atlassian.net/browse/WOO-573  OpenCatalogi repair-service doc-schema fix (Te Deployen, Subtaak) — PR #1483 open
```

**Thread reply:**

```
Op portaliq:
Portal open-site actie afgerond en gemerged, inclusief self-review fixes.
REUSE.toml gaps gefixt en LICENSES/ toegevoegd.

Op WOO-556 functioneel testen (Portaliq + OpenRegister + nextcloud-vue):
nextcloud-vue hard-coded API-URL's gefixt zonder generateUrl.
OpenRegister dubbele schema-imports bij herhaalde config-import gefixt.
OpenRegister tijdzone-offset bug bij date-time opslag gefixt.

Op opencatalogi:
FTS-hotfix voor acato op de 1.x stable-lijn klaargezet.
Repair-service uitgebreid met document-schema en NL leesregel-keys.

Op hydra + .github:
Playwright-MCP CI-fix gemerged: browser-1 default, seven-browser pool optioneel.
Server-versie gepind en proces-groep kill toegevoegd aan playwright-mcp CI.
Global-settings unlock-instructies gefixt, ontbrekende chmod-stap toegevoegd.
Learnings uit recente review- en report-out-sessies vastgelegd.

5 PR reviews uitgevoerd verspreid over keepiq, thematiq

PR's:
:large_green_circle: https://github.com/ConductionNL/portaliq/pull/513 — portal open-site actie
:large_green_circle: https://github.com/ConductionNL/portaliq/pull/519 — self-review fixes op #513
:large_green_circle: https://github.com/ConductionNL/.github/pull/745 — playwright browser-1 default docs
:large_green_circle: https://github.com/ConductionNL/hydra/pull/653 — playwright browser-1 default hotfix
:large_green_circle: https://github.com/ConductionNL/.github/pull/750 — global-settings chmod-fix v2.4.6
:large_yellow_circle: https://github.com/ConductionNL/portaliq/pull/521 — REUSE.toml + LICENSES/ gaps
:large_yellow_circle: https://github.com/ConductionNL/opencatalogi/pull/1482 — WOO-572 FTS-hotfix acato
:large_yellow_circle: https://github.com/ConductionNL/opencatalogi/pull/1483 — WOO-573 repair-service doc-schema
:large_yellow_circle: https://github.com/ConductionNL/nextcloud-vue/pull/1106 — WOO-560 hard-coded URL fix
:large_yellow_circle: https://github.com/ConductionNL/openregister/pull/3639 — WOO-567 tijdzone-offset fix
:large_yellow_circle: https://github.com/ConductionNL/openregister/pull/3638 — WOO-563 dubbele schema-import fix
:large_yellow_circle: https://github.com/ConductionNL/hydra/pull/656 — playwright-mcp server pin + process-group kill
:large_yellow_circle: https://github.com/ConductionNL/hydra/pull/655 — back-merge main → development

Legenda: :large_green_circle: merged · :large_yellow_circle: open
```

Note what is **absent** and must stay absent: no `Report out:` heading, no
`Vandaag afgerond en gemerged` / `Open PR's vandaag geopend` URL sections, no `Issues:` list (no
GitHub issues were touched — only Jira, which lives in the main post), no unicode emoji anywhere.

### Style B — sectioned with bare context lines

For days where each work-area benefits from a short Dutch context blurb (internal tool names, skill jargon) and the accomplishments-per-area justify their own section. Use when one area is clearly the headline and needs framing for non-Conduction readers.

Context blurb is bare (no parens), one line, ≤ 12 words. Each accomplishment below it is a strict one-line outcome ending in a period — no semicolons, no `+ daarnaast`, no compound sentences.

```
Op Conduction/.github + conduction-website:
Academy-tutorials + repo-purpose docs voor onboarding nieuwe devs.
Twee-repo-split (Hydra vs .github) uitgelegd in .github (PR #52) en academy (PR #21), met quick-setup cheat-sheet en TL;DR callouts.
Academy cross-links + "Clone the Hydra repo" sectie toegevoegd aan .github (PR #51).
Hydra clone URL gefixt + "follow along" callouts in academy (PR #20).
OS-lijst EN↔NL gesynced en /nl/-prefix op Deel-5 link gerepareerd (PR #23).

Op openwoo-app-website:
api-koppelvlak docs — splitsing primary/secondary + overview-feedback ronde.
API-overview gesplitst in primaire (OpenCatalogi) en secundaire (OpenRegister) route, met endpoint-paden + clickable refs (PR #25, #27, #28).
Documentation-branch via twee sync-PR's gepromoveerd naar main (PR #24, #26).
Review-feedback op Remko's PR #23 afgerond.

PR's:
:large_green_circle: https://codeberg.org/Conduction/.github/pulls/51 — academy cross-links + Hydra clone section
:large_green_circle: https://codeberg.org/Conduction/.github/pulls/52 — Hydra-vs-.github split + quick-setup cheat-sheet
:large_green_circle: https://codeberg.org/Conduction/conduction-website/pulls/20 — academy: Hydra clone URL + follow-along callouts
:large_green_circle: https://codeberg.org/Conduction/conduction-website/pulls/21 — academy: twee-repo-split + quick-setup TL;DR + NL sync
:large_green_circle: https://codeberg.org/Conduction/conduction-website/pulls/23 — academy: OS-lijst EN↔NL + /nl/-prefix Deel 5 fix
:large_green_circle: https://codeberg.org/Conduction/openwoo-app-website/pulls/24 — sync: merge main → documentation
:large_green_circle: https://codeberg.org/Conduction/openwoo-app-website/pulls/25 — api: /api/ split in primary + secondary routes
:large_green_circle: https://codeberg.org/Conduction/openwoo-app-website/pulls/26 — sync: merge documentation → main
:large_green_circle: https://codeberg.org/Conduction/openwoo-app-website/pulls/27 — api-overview feedback: clickable refs + endpoint paths
:large_green_circle: https://codeberg.org/Conduction/openwoo-app-website/pulls/28 — api-overview feedback: port naar main (mirror van #27)
:large_yellow_circle: https://codeberg.org/Conduction/conduction-website/pulls/22 — release: promote documentation → main

Legenda: :large_green_circle: merged · :large_yellow_circle: open
```

**Spacing**: one blank line between sections, NO blank line between section header (`Op X:`), context line, and the first accomplishment — they sit together as a single block. The PR's: list header sits directly above the first URL line (no blank line).

### Picking a style

- **Style A** when there are ≤ 4 themes, each one-liner-fits, and no per-area context blurb is needed (everything is within Conduction's shared vocabulary).
- **Style B** when one or more sections use internal jargon needing a context blurb, when the section has multiple accomplishments worth itemising, or when a section needs a forward-looking sub-note ("Ben nog bezig met …").
- Mixing is fine — a Style-B section for the headline area + Style-A bullets for quick wins is a valid hybrid. Match the structure to the work, not the other way around.

> **Removed 2026-09-11:** a second "Thread reply" example used to sit here showing
> `Vandaag afgerond en gemerged :large_green_circle:` + `Open PR's vandaag geopend :large_yellow_circle:`
> URL sections. That shape is retired — every PR belongs in the `PR's:` list exactly once. The
> example was the reason the retired shape kept reappearing in generated output.
## Rules for filling

- Dutch language throughout.
- Heading is exactly `Report out:` — plain text, no bold, no emoji, no decorations, **no date, no day name**.
- One blank line between heading and first section.
- **No leading `- ` dashes** anywhere — body lines, PR's: list, Issues: list. The user applies Slack's bullet formatting after pasting.
- **First-person singular `ik`** — not `we`. Wilco reports his own work.
- Group by **work-area** with `Op {repo}:` / `Voor {org/repo}:` intro lines, optional **bare context line** (no parens, ≤ 12 words) directly underneath, then one accomplishment per line.
- **Strict one outcome per line.** Each body line is a complete sentence ending in a period. NO semicolon-chaining, NO `+ daarnaast`, NO compound "X gemerged; Y dezelfde dag opgepakt" lines — split into two separate lines instead. Slack's vertical stacking does the grouping for you.
- **Compactness target: 8–15 words per body line, hard cap ~20 words.** Drop adverbs and "vervolgens / dezelfde dag / daarnaast" connectors. Detail belongs in the linked PR title.
- Lead each section with the **most meaningful work** (meta-work > implementation PRs of similar magnitude).
- Add a **forward-looking sub-note** at the end of a section when work continues — never include blockers.
- **No internal blockers / analytical reasoning** in the body — only outcomes.
- Inline a **user-visible result URL** (`https://openwoo.conduction.nl` etc.) when same-day work changed a customer-facing thing.
- When referencing "next" days in forward-looking notes, match the running user's work schedule (consult per-user memory for non-standard work weeks).
- **Only include PRs the user authored or merged today.** PRs by team members in the same repos do not belong here.
- Lists (PR's:, Issues:) contain bare full URLs followed by ` — {short description}`. Do NOT wrap URLs in Slack's `<URL|label>` syntax — copy-paste from the chat composer breaks it.
- Body lines MAY use `PR #N` shorthand for items already linked in the lists below; items referenced only in the body must be full URLs.
- Combine related commits into one line — never one line per commit.
- Lead with the **outcome**, not the activity. No method counts, PR-volume tallies, or "status update geplaatst" suffixes — detail belongs in the linked PR/issue.
- One emoji per PR — pick Set A (🟢/🟡) or Set B (✅/🆕/🟠) for the whole message; never mix sets in one message. Never combine emojis on one PR.
- **Issues section is fully optional and is omitted entirely when empty** — no header, no "geen issues vandaag" stub, no "n.v.t.". Include the `Issues:` block only when at least one issue was tracked, commented, or closed today. Same rule applies to `PR's:` (omit if zero PRs touched today).
- End with a one-line legend rendering only the symbols actually used (`Legenda: :large_green_circle: merged · :large_yellow_circle: open` for Set A, `Legenda: :white_check_mark: merged · :new: nieuw vandaag · :large_orange_circle: open` for Set B).
- The optional `{FINAL_NOTE}` appended before the legend (blockers, plans for next working day).

## Output formatting

Emit exactly two fenced markdown blocks in the skill's final chat response, labelled `Main channel post` and `Thread reply` respectively. Do not wrap them in additional prose — the two blocks ARE the deliverable. Everything the user needs to paste is inside them.
