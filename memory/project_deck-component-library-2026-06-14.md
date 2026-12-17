---
name: deck-component-library-2026-06-14
description: Conduction design-system slide-deck component library (cn-deck) + a client deck folded in as example + .odp
metadata:
  node_type: memory
  type: project
  originSessionId: c5d553a9-6928-4c22-986e-d2ec7f1099fd
  hub: hub_programmes
  visibility: public
---

Built a reusable HTML slide-deck component library in the **design-system** repo
(`apps-extra/design-system/`, own git repo, serves from `main` to identity.conduction.nl).

**What exists now (on branch `feat/deck-component-library`, NOT yet committed/pushed):**
- `preview/decks/cn-deck.css` + `cn-deck.js` — vanilla custom elements `<cn-deck total="N">` + `<cn-slide layout="..." eyebrow="..." [nodeco]>`. JS auto-numbers slides (`03 / 16`), injects eyebrow + layout-inherent hex decoration, and runs a fit-to-screen **present mode** (Present button, arrows/space/PageUp-Down/Esc, fullscreen). No build step.
- **16 layouts**: title, intro, agenda, content, stats, quote, section, horizons (two-col cards), spotlight, comparison, columns (three role cards), questions (numbered grid), image, timeline, contact, logo-wall.
- `preview/decks/template.html` — REWRITTEN: was the generic "Acme BV" 12-layout demo, now IS the real **client architecture start-session deck** (16 slides) built on the components. Source came from user's `.odp`; PDF text-doubling glitches (werkt./loopt./heeft heeft) were a PowerPoint shrink-to-fit artifact, not real content.
- `preview/decks/odf/template.odp` — the user's real client `.odp`, **trimmed from 27→16 slides** (dropped 11 PowerPoint scratch slides: i-Visie 2030, JAREN 80/90, InformatieManagement etc.; kept only draw:pages named `Slide 1..16`). Re-zipped with mimetype stored first. Fixes the long-standing 404 download. ~3.4MB.
- `brand/assets/backgrounds/honeycomb-mesh-dark.svg` — new tileable white-hex mesh for dark slides (cobalt `--c-blue-cobalt` #21468B surfaces).
- `preview/decks/index.html` — rewritten as component docs (API snippet + 16 layout mini-preview tiles).

**Key facts / gotchas:**
- Dark slides (title/quote/section/image/`.is-dark`) need EXPLICIT `color:#fff` on headings — `preview.css` global `h1/h2{color:cobalt}` beats inherited white → invisible heading bug (hit it on title h1 + image h2).
- Decorations are `z-index:-1` + `cn-slide{isolation:isolate}` so they sit behind content but above the slide bg. An earlier blanket `cn-slide > *{position:relative}` rule broke grid/flex layouts (forced absolute chrome into flow) — removed.
- `_site/` is a COMMITTED build artifact but CI (`.github/workflows/pages.yml`) rebuilds it from `preview/` on push to main (`cp -r preview/. _site/`) — do NOT hand-edit `_site/`.
- design-system CLAUDE.md says commit+push to `main` after each task (served live from main); I branched per global rule — **decision pending with user**.

**Design refinements (user feedback, all done + verified):**
- Dark-slide honeycomb is now SEAMLESS (touching hexes) — `honeycomb-mesh-dark.svg` rewritten as a 5-hex pointy-top tile, R=10, col pitch √3R, row pitch 1.5R; CSS `background-size: 27mm 46.8mm`.
- Decoration is the Conduction brand mark, not floating hexes: new `brand/assets/avatar-conduction-orange.svg` (orange hex + white C) on title/section/image; `avatar-conduction-white.svg` on contact. Injected as `<img>` by cn-deck.js `_decorate`. Dropped the old `.cn-deco-cluster` (2 transparent hexes) + `.cn-deco-hex`.
- Dark slides have a left→right fade (`::before` linear-gradient cobalt→transparent, z-index:-1) so left-aligned text stays readable over the mesh.
- **Contact/closing is now a DARK slide**: blue honeycomb bg, WHITE cards (were blue), text recolored (white h2, cobalt-200 lede/role/email, dark card text), white Conduction C bottom-right.
- **FLAT — no shadows** (huisstijl): removed `cn-slide` box-shadow (→ 1px cobalt-100 border for gallery). GOTCHA: deck `.card` class collided with **preview.css's generic `.card`** which sets `box-shadow: var(--shadow-2)` → leaked drop-shadows onto cards ("shades"); killed via `cn-slide .card/.stat-card/... { box-shadow:none }` and `.layout-tile .preview * { box-shadow:none }` in index.
- Added `?v=2` cache-bust to cn-deck.css/js refs in template.html (browser was caching old JS during iteration; also helps GH Pages).

**NOTE — divergence:** these refinements are HTML-only. `template.odp` is still the user's original (trimmed) Impress design and does NOT have the seamless mesh / C-mark / fades / flat-contact. Re-export from HTML when the .odp needs to match.

**SHIPPED:** committed + pushed to `codeberg origin/main` (2 commits: `29f26cb` library+example deck+odp, `e1e8bbf` C-as-honeycomb-cell). Deploys via `.github/workflows/pages.yml` to identity.conduction.nl. feat branch deleted. `.odp` LibreOffice-verified structurally (opens, clean 16-page PDF).

**Final deco refinement:** the Conduction mark (orange hex + white C, `avatar-conduction-orange.svg`, C scaled 0.82 for padding) is sized to exactly ONE background honeycomb cell (27mm flat-width / 31.18mm vertex-height = the mesh background-size) and grid-aligned via absolute left/top in mm (mesh tiles from padding-box origin, abs-pos shares it) so it reads as a single filled cell, not a floating hex. Same mark on all dark slides incl. contact. Cache-bust now `?v=3`.

**STILL OPEN:** `template.odp` does NOT reflect any of the HTML refinements (seamless mesh, C-cell, fades, flat, blue contact) — it's the user's original trimmed Impress file. Re-export from HTML if parity needed. User still reviewing slides live (server `python3 -m http.server 8099` in design-system root).

Verified in browser (Playwright, served via `python3 -m http.server`): all 16 slides render faithfully to the PDF, page numbers, decorations, present mode all work.
