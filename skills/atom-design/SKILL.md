---
name: atom-design
description: Create, animate, register and verify a Conduction design-system atomic (AppMock variant, LeafMock, WidgetMock, SidebarMock, FlowMock/BuildMock/KanbanMock-class standalone mock, AgentTrace). Carries the animation guidelines distilled from the 2026-08 animated-atomics programme — the running-prop contract, seamless-loop rules, reduced-motion end states, the mover/stagger/path-draw patterns, and the verification bar (render tests + static twins + computed-style sampling). Trigger on "add an atom", "new AppMock", "animate the X mock", "the atomic for app Y is wrong/stale", "maak een atoom", or any request to add or change a product-page mock in design-system/docusaurus-preset.
---

# atom-design

You are creating or changing an **atomic**: one of the token-built abstract product visuals in `design-system/docusaurus-preset/src/components/`. They are the design system's product screenshots — greeked, honeycomb.io-level abstraction, tokens only — and since the 2026-08 programme **every atomic animates its app's core verb**. A new atom without an animation is unfinished; an animation without a story is decoration.

## Read before touching anything

1. `design-system/CLAUDE.md` and `design-system/SKILL.md` — brand rules (one orange, hex families, proportion).
2. **Reference implementations, one per pattern** (read the one your work resembles):
   - `KanbanMock/` — travelling mover with exact `calc()` slot coordinates; counts and € KPIs change ON the landing beat.
   - `FlowMock/` — SVG `pathLength="1"` + `stroke-dashoffset` line draw; timed halo pulses; a deliberate hold (the approval beat) carrying the component's single orange.
   - `BuildMock/` — one long single-timeline loop (press → pick → drag → snap).
   - `AppMock/variants/PortaliqMock.jsx` — pure keyframes on existing markup, zero new elements (the cheapest good animation).
   - `AgentTrace/` — per-line reveal via an index-driven `animation-delay` custom property; total duration derived from line count.
   - `AppMock.module.css` — the shared `.static` + `prefers-reduced-motion` block and the `--am-dur` duration-token convention.
3. `docusaurus-preset/ANIMATION_ROADMAP.md` — what is planned, deferred, and why.
4. The app itself: `apps-extra/<app>/src/manifest.json` (pages, widgets) and `appinfo/info.xml`. **The mock must depict what the app does today.** If the app outgrew the mock (it happens: HRMQ was an address book while the app was payroll), rework the content first — never animate a lie.

## Designing the atom

- **One loop = one story**, the app's core verb in beats a business owner recognises: the bank line that reconciles, the vote that flips to adopted, the word that blacks out. Pick the verb from the app's manifest, not from imagination.
- Tokens only (`--c-*`); the five hex families are categories (lavender=process, mint=integrate/confirm, forest=data, terracotta=documents/before-state, workspace-blue=Nextcloud). Coral and gold are **reserved** — never accents (there is a regression-test pattern for this; keep it).
- **One orange maximum per component, and it must be the story's key beat** (an approval flash, the edit button) — most atomics use none. Red/vermillion = failure states.
- Rectangles do, hexagons indicate; pointy-top hexes only.
- Greeked bars for text; real words only where the story needs one label.

## Animating it — the contract

- **`running` prop, default `true`**, forwarded through the family (AppMock forwards to variants). `running={false}` and `@media (prefers-reduced-motion: reduce)` both apply the `.static` class: **the meaningful END state, not the initial state** (the deal already moved, the words already blacked out) — reduced motion must never hide the story.
- **Durations via custom properties** in the family convention (`--am-dur`, `--fm-dur`, `--km-dur`, `--lm-dur`, …) so a page can retime everything from one place.
- **Loops are seamless**: reset through an opacity swap or a state that equals the start — never a visible rewind.
- **Layout-safe motion**: `transform`/`opacity` only where the element participates in layout (`scaleY` for bars with `transform-origin: bottom`); never animate `left/top` on elements positioned by inline styles (MockScene lesson).
- **Travelling elements** are absolutely-positioned movers with slot coordinates in `calc()` from shared custom properties — then *measure* the landing (the KanbanMock bar: dx 0.00px at two frame widths). By-eye percentages mixing %- and px-chrome will drift.
- **Line/path draws** use `pathLength="1"` + `stroke-dashoffset`; **staggers** use an index-driven `animation-delay` custom property set inline from the map index.
- Numbers, counts and KPI bars **change on the beat the story lands**, not on a loop timer.
- Watch the cascade: a `.static` override must actually win (equal-specificity `display` rules have silently lost before — verify with reduced-motion emulation, not by reading the CSS).

## Registering it

- Export from `src/components/index.js`; AppMock variants also join the `VARIANTS` map in `AppMock.jsx` (aliases allowed — `openwoo → opencatalogi`).
- Add/refresh the row in `MISSING_COMPONENTS.md` and a specimen page under `preview/components/` (copy a sibling's structure) when the atom is standalone.
- Slug must match `apps-registry.js` and the consuming site's usage.

## Verification bar (all layers, name them in your report)

1. **Render tests** (`npm test` in docusaurus-preset): SSR smoke over every slug/kind you touched, static-plumbing assertion (`running={false}` ⇒ `.static` present), the reserved-family guard, and any arithmetic the story claims (KPI totals balance).
2. **Live computed-style sampling** in a real browser with the raw module CSS (the static-kit consumption path): prove motion by sampled property change **with the static twin as the negative control**, and prove `prefers-reduced-motion` freezes everything at the end state.
3. **Screenshots** mid-loop and static, visually reviewed — this is where dead bands, unstyled buttons and oversized panels get caught.
4. A check that did not run looks exactly like one that passed: positive-control every new guard (make it fail once).

## Shipping

- Branch from `design-system` `origin/main`, conventional `feat(preset):`/`fix(preset):` commit (a feat cuts a minor release on merge via semantic-release + npm trusted publishing — verify the release by `npm view @conduction/docusaurus-preset version`, never by the run colour).
- PR to `main`; the quality contexts must pass (`branch-protection / check-branch` fails by design on feature→main there until the branching-model decision lands — note it, don't chase it).
- Consumers (conduction-website and the docs sites) get the atom only after they bump the preset — a page written against an unreleased atom renders the fallback frame. Check `node_modules`, not the source repo.
