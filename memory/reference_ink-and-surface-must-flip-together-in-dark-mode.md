---
name: ink-and-surface-must-flip-together-in-dark-mode
description: "Migrating text colour to dark-aware tokens without migrating the surfaces under it inverts the failure instead of fixing it, and made the navbar worse"
metadata:
  node_type: memory
  type: reference
  originSessionId: 20ca1ae1-6b26-43fa-a10c-3f008cdc3752
  modified: 2026-09-19T08:11:38.896Z
  hub: hub_ui-layer-traps
  visibility: public
---

conduction.nl ships dark mode to every OS-dark visitor
(`respectPrefersColorScheme: true`), while components set colour from the RAW
palette (`color: var(--c-cobalt-700)`) instead of the semantic layer. A raw
palette token cannot flip, so the Infima background went dark underneath text
that stayed navy. Measured 2026-09-19: **1,362 elements under 1.5:1 across 121
of 163 pages**, the homepage `h1` at exactly **1.00**.

🔑 **Fixing the ink alone makes it worse, not better.** After migrating 384
`color:` declarations and rebuilding, the navbar links measured **1.29** where
they had been fine: the navbar hardcodes `background: white`, so light ink
landed on a white bar. Ink and surface are one change. Ship them together or
the failure just moves.

🔑 **Add tokens whose LIGHT value is identical to what they replace.**
`--conduction-color-text-strong: var(--c-cobalt-900)` in light and
`var(--c-white)` in dark makes "light mode is unchanged" a provable assertion
rather than a hope: re-run the contrast sweep in light and require the same
numbers. Mapping to an existing token would have silently restyled light mode,
because `--conduction-color-text-default` is `--c-blue-cobalt` (#21468B), not
cobalt-900 (#0A172F).

🔑 **Not every light surface should flip.** Third-party logos are drawn for a
white ground (brand rule), and app mockups depict light-mode screenshots.
Name the exception as its own token (`--conduction-color-surface-plate`, white
in both modes) so the next sweep reads it as deliberate instead of "fixing" it.

## Two ways the scripted migration nearly shipped wrong

🔴 **`color:` is a SUBSTRING of `border-color:`.** The first pass rewrote 58
`border-color`/`outline-color` declarations nobody asked it to. Anchor on the
property boundary: `(?<![\w-])color:`. Reading the diff is what caught it, not
the exit code.

🔴 **`tokens.css` has TWO dark contexts**, `:root[data-theme="dark"]` AND
`@media (prefers-color-scheme: dark)`. A token defined in only one reverts to
its light value for exactly the readers dark mode is for. Assert the count
(`grep -c -- "--token:"` must be 3: light plus both dark contexts) rather than
editing the first match you find.

Related: [[a-bare-1fr-grid-track-refuses-to-shrink]] (the same shape: one
systemic mistake repeated in hundreds of places, fixed at the token layer),
[[overflow-clip-turns-layout-overflow-into-unreachable-content]].

## Three timing artefacts, each of which looked like a real defect

A contrast suite reads colours, and colours settle late. All three of these
produced confident, specific findings that were not real:

🔑 **Reading in the same tick as the theme switch** returns PRE-switch values
on a busy page. `/academy/` reported 197 findings whose cards were already
correct. Wait two frames plus a short settle.

🔑 **Mid-transition blends.** Cards animate `background` over 160ms, so a read
during the swap is a colour from neither theme: white on rgb(231,233,236), a
grey that is nowhere in the palette. Inject
`*{transition:none!important;animation:none!important}` BEFORE setting the
theme.

🔑 **A lazily injected stylesheet that has not parsed.** Same family, different
cause; see the footer case in [[the-docusaurus-dev-server-serves-a-cached-static-file]].

🔑 **Prove a timing fix by repetition**, three consecutive green runs, and keep
a control that still fails (the live site) so the suite is shown to
discriminate rather than merely pass.
