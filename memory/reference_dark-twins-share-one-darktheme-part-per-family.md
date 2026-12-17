---
name: dark-twins-share-one-darktheme-part-per-family
description: "A screens dark twin <Board>Dark is the light board with cn-d on the root and one shared DarkTheme<Family> part imported after its helmet; the flattener tokenises every hex, so inline overrides are [style*=\"background: #hex\"] and a bare [style*=\"color: #hex\"] also matches border-color."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  visibility: public
---

In ConductionNL/design-system `screens-src/conduction/` (16 Dec 2026, PRs #1549, #1557, #1558) a dark twin is not a copy with its own override block. `<Board>Dark.dc.html` is the light board with `cn-d` added to the root class, the root's inline `color: #152d5c; background: #eef2f8|#ffffff` swapped to `#dce3f0` on `#0a172f`, then `<dc-import name="DarkTheme<Family>">` right after the board's own `<helmet>`, then a second helmet holding only the twin's own residue. Cascade: board base, shared part, residue. Families: `DarkThemePt`, `DarkThemeLp`, `DarkThemeWork` (Shell, Dialog, Notifications, CnKq, CnSetup, Components, Header, Sidebar, AppMenu), `DarkThemeSite` (SiteHeader, Hero, SiteFooter, Landing, SignIn). A fix in the part reaches every twin of the family; the generator is `mkdark.py` in the lane scratchpad (`--pt`, `--work`, `--site`, default Lp).

Three traps that cost rounds:

- **The part must be helmet-only.** A hidden `<span>` body node in a shared part shifted every importing board by 1 px.
- **The flattener rewrites every hex into `var(--sc-*, #hex)`, in `<style>` rules and in inline `style=` attributes alike.** Attribute overrides therefore stay as `[style*="background: #eef2f8"]`; both sides are rewritten the same way and keep matching. Do not set `--sc-*` tokens on `.cn-d` to flip a family: the dark part's own `#dce3f0` text rules are tokenised too and would flip with them.
- **A bare `[style*="color: #c64e0b"]` also matches `border-color: #c64e0b`.** It recoloured the text of an orange button whose inline style only set background and border. Scope such overrides to the element (`.cn-btn[style*="background: #c64e0b"]`) or anchor on the preceding `; `.

Gate: `~/memcap-work/environments/sweep/boards-wcag.mjs conduction-<prefix>` against the preview on :8765; `boards-detail-prefix.mjs` names the failing nodes with fg/bg. Lp phone twins show `.cn-goal`/`.cn-crit` rows and red `#8d1720` states that the desktop twins do not, so gate every twin, not one per family.

Related: [[boards-for-restyled-apps-follow-the-real-dom]] · [[design-system-board-sources-five-traps]] · [[ink-and-surface-must-flip-together-in-dark-mode]] · [[a-css-rule-cannot-retheme-prism-tokens]] · [[screens-on-identity-conduction-nl]]
