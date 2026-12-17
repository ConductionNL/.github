---
name: design-system-adoption-silent-failures
description: "Five ways adopting a third-party design system fails while the page still renders — vendored @font-face, positional CSS selectors, blanket link colours, fixture-narrow comparisons, and a test pinning the broken shape."
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-16T13:21:48.680Z
  hub: hub_patterns-research-and-reasoning
  visibility: public
---

Adopting the NL Design System's CSS in portaliq's site renderer (2026-08-16).
Five defects shipped. **Not one broke anything a functional test looks at** —
the page rendered, links worked, the API returned correct data, the suite was
green. All five were observable only through **computed style and geometry**.

## 1. Vendored CSS carries ROOT-RELATIVE `@font-face` urls

CSS captured from a site that serves it from ITS root has
`src: url(/static/fonts/x.woff2)`. Root-relative resolves against the
**ORIGIN**, not the stylesheet — served from `/apps/<app>/css/nlds/` it asks
for a path the app does not own. Measured: four requests, four 404s,
`document.fonts` reporting `Roboto 400 error`, and the whole portal drawn in
Arial.

🔑 **A missing webfont does not fail loudly; it silently redraws the entire
site in something else.** The only symptom was boxes sized from text coming out
**one pixel short** (a fallback face has a different intrinsic line box). I
spent a long time hunting a 1px nav-bar delta that was really "no webfonts at
all".

🔑 **`getComputedStyle().fontFamily` returns the DECLARED string, not what
rendered.** `.logo-text` reported `Avenir` and read as a MATCH while rendering
in Arial. The instrument that actually discriminates is a **canvas text
probe**: `ctx.font = <resolved font>; ctx.measureText(probe).width`. Matching
to 2 decimals (655.78) is real glyph metrics; a matching family name is not.

Fix: a hand-written sheet re-declaring the same families/weights with urls
relative to itself, linked **last** (same family+weight+style ⇒ last wins).

⚠️ **Check the LICENCE before vendoring a font.** Reading the `name` table of
the files the reference served: Roboto is Apache-2.0, but Avenir LT W01 and
Gill Sans W01 are Monotype/Linotype "all rights reserved" with a
notification-of-licence clause, and Tisa Sans Pro is Monotype. Ship only the
redistributable ones; make the rest a **gitignored drop-in slot** so a licensed
deployment fills it in and everyone else falls through the stack.
Decode a woff2 without fonttools: read `totalCompressedSize` at offset 20, brute
the brotli stream offset in node, `strings` the result — but **require
`out.length > 0`**, an empty brotli stream decompresses fine and reads as "no
match".

## 2. CSS that selects on `:first-of-type` / `:last-of-type:not(:only-of-type)`

The footer's CSS keyed entirely on POSITION:

    .ac-footer section:first-of-type                      { 96px band }
    .ac-footer section:last-of-type:not(:only-of-type)    { 28px strip }

`.ac-footer__sub-footer` appeared in **NO rule**. A single
`<section class="ac-footer__sub-footer">` was `:only-of-type`, so it took the
FIRST band's styling and the `:not(:only-of-type)` guard **deliberately
excluded it from the rule it was named after**.

🔑 **A class name is not evidence the CSS uses it.** Grep the stylesheet for
the selector before trusting the markup. 🔑 **Element COUNT can be
load-bearing** — here the second section is what makes the first one correct.

## 3. A blanket link colour beats the design system, and can be a contrast bug

`.pq-site :any-link { color: var(--pq-link-color) }` — one selector, every
anchor. Scoped Vue styles load last, so it beat
`.ac-footer a { color: inherit }`. Footer links computed **rgb(0, 68, 136) on a
rgb(0, 69, 137) band**: present, focusable, clickable, **invisible**, on a
government portal, from a rule whose whole purpose was to make links look right.

🔑 **A portal-wide colour override cannot know the background it lands on, so
it cannot be correct.** The design system colours links per context
(`.ac-footer a`, `.ac-c-navigation__*`, `.utrecht-link`) precisely because
contrast is only reasonable about against a known surface.

Same shape twice more: a scoped `font-weight: 600` beat the system's 500 (a
heavier glyph is a taller line box ⇒ 54px vs 55px), and `main` was the only
region emitting content outside `.container` (body copy at x=0 while nav and
footer began at 40).

## 4. A comparison is only as wide as its FIXTURE

The submenu was tagged `ac-c-navigation__ul` — the **top-level bar class** —
because it is also a list of nav items. That class is `display: flex` and in
flow, so children rendered as an extra 55px strip and the bar came out **110px
against the reference's 55**.

It survived an entire pixel-parity pass reaching 17/17 because the portal being
compared **had no child items**. The other portal on the same build was
visibly wrong.

🔑 **Before believing a parity result, ask which code paths the fixture never
exercised.** Then check a second fixture that does.

The reference's answer: `ac-c-navigation__dropdown` — `position: absolute;
display: none`, revealed by `.isOpen`. **Out of flow is the point**: it cannot
alter the bar's height open or closed.

⚠️ An existing e2e asserted the child link `toBeVisible()` and **passed for the
wrong reason** — the submenu was permanently open.

## 5. A test can pin the BROKEN shape and read as coverage of it

`portalMessage` declared `x-openregister-mcp: { search: {...}, get: {...} }`.
The dialect is `{ enabled: <bool>, tools: { <verb>: {...} } }`. Two faults at
once: no `enabled` gate (⇒ OpenRegister's save-time validator REJECTS the
schema) and verbs outside `tools` (⇒ the validator never looks there, so the
block declared nothing while reading as though it did).

**The importer dropped that ONE schema and reported
`{"success":true,"message":"Configuration imported successfully."}`.** 12 of 13
landed. Every Playwright run on `development` then died in its seed with
`schemas missing after import: ['portalMessage']` — **the entire e2e suite was
dark**, and the only symptom pointed at an import that was reporting success.

🔴 **`testPortalMessageDeclaresReadOnlyMcpDialect` asserted
`array_keys($dialect) === ['search','get']`** — it pinned the defect — and its
docblock claimed that assertion was what made the validator accept the schema
at import. **It never ran the validator.** The bug had a green test on top of it.

🔑 **Run the real validator against the real file** (`php -r` requiring the
class from the other app) rather than re-deriving the rule. A checker built
from the same source as the bug agrees with the bug and reports zero.
🔑 A new checker must **fail when it finds nothing to inspect** — "no schema was
checked" and "every schema passed" were exactly the two outcomes this made
indistinguishable.

⚠️ **The version bump is load-bearing, not bookkeeping.** An import SKIPS a
schema whose deployed version already meets the declared one, and the escape
hatch compares only properties/required/authorization — **never the
annotation**. See [[annotation-only-schema-change-never-deploys]].

## What actually worked as an instrument

- Measure the reference and ours with the **same script**, diff programmatically
  — not against a hand-typed table.
- **Run the positive control**: feed the harness deliberately wrong values and an
  unknown key, and confirm it reports failures (it must flag an unknown key, not
  silently match).
- For a fix, **rebuild with the regression reintroduced and watch the test go
  red** (`Expected: 55, Received: 110`), then restore.
- Put the guard in **Playwright**, at exact values. A tolerance wide enough to
  absorb a missing webfont is wide enough to absorb the bug.

See also [[design-system-playwright-check]], [[api-green-is-not-ui-green]].


## Index lines moved out of MEMORY.md (2026-08-16, size budget)

- 🔴🔥🔥🔥 **FIVE WAYS ADOPTING A DESIGN SYSTEM FAILS WHILE THE PAGE STILL RENDERS** — all invisible to functional tests, only observable via COMPUTED STYLE + GEOMETRY. **Vendored CSS carries ROOT-RELATIVE `@font-face` urls** ⇒ 404s ⇒ the site draws in Arial. 🔑 **`getComputedStyle().fontFamily` is the DECLARED string, not what RENDERED** — use a **canvas `measureText` probe**. ⚠️ check the font LICENCE.
- 🔑🔥🔥 **CSS can key on `:first-of-type`/`:last-of-type` and NEVER on the class the markup wears** — a lone element is BOTH; **element COUNT is load-bearing**. 🔴 **a blanket `:any-link` colour beats the design system.** 🔑🔥🔥🔥 **A COMPARISON IS ONLY AS WIDE AS ITS FIXTURE** — 17/17 parity while the submenu doubled the OTHER portal's nav bar.
- 🔴🔥🔥🔥 **A TEST CAN PIN THE BROKEN SHAPE AND READ AS COVERAGE OF IT** — it asserted the invalid shape and **never ran the validator**; the importer dropped ONE schema, printed "imported successfully" ⇒ **the e2e suite was dark**. 🔑 run the REAL validator on the REAL file; a checker must **FAIL when it inspects nothing**.
