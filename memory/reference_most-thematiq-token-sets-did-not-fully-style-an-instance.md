---
name: most-thematiq-token-sets-did-not-fully-style-an-instance
description: "Measured 2026-10-04: only 2 of 59 thematiq token sets were selectable (a stale SELECTABLE_SHIPPED_SETS constant), 41 of 52 sets define only --nldesign-* while portaliq's site reads --utrecht-*, 33 name fonts thematiq did not ship (Arial fallback), and the audit called every set complete"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: cba7bd20-45b6-47b7-91a6-d15d3b41d193.md
  visibility: public
---

Ruben's ask (2026-10-04): every thematiq theme/token set must fully style a Nextcloud instance and a portaliq site, conformant to that organisation; extend the sets that fall short.

What was true before the fixes:
- **Selectable 2 of 59.** `TokenSetService::SELECTABLE_SHIPPED_SETS = ['nextcloud','cunningham']`; its docblock's exit condition (vocabulary allow-list empty) was already met. Deleted in thematiq#1038: 58 selectable, `conduction` withheld (it is the shared role layer, no theme of its own). Applying `leiden` then linked `css/tokens/leiden.css` live.
- **Two token layers.** portaliq's site reads `--utrecht-*`; 41 of 52 sets define only `--nldesign-*` (8 carry the role layer). `css/public-bridge.css` fills the gap but portaliq never linked it, and it must load AFTER the vendored sheets (before them it loses two `:root` declarations and the header stays white). Den Haag component CSS has no fallback values, so a theme without its tokens renders those components unstyled.
- **Bridge-zero is not unstyled.** 42 of the bridge's 84 declarations fall back to the set's own `--nldesign-*` tokens; amsterdam and rijkshuisstijl differ on 32 of 84. Bridge-zero means NL DS geometry with the set's own colours.
- **Fonts**: 33 sets named a family thematiq did not serve (vng Avenir, rotterdam Bolder, DIN, Lato...), silently Arial; thematiq#1025 self-hosted the OFL/Apache ones and flags the licensed ones as needing an upload. 34 sets have no logo.
- **The audit lied**: it checked 26 semantic tokens with an empty exception list; it fell back to `theming.background_color` (the login colour) instead of the white page; it could not parse `hsl()`/`color-mix()`, so those pairs were "unevaluated" while the verdict read pass.

**How to apply:** measure a theme on a rendered page (computed `--utrecht-*` values on the element the rule targets, e.g. `body` for dark mode, not `:root`), never from the audit's verdict alone. Custom-app assets serve under `/custom_apps/<app>/`.

Related: [[app-theming-belongs-to-nldesign]] [[design-system-adoption-silent-failures]] [[lasuite-parity-and-govt-theming]] [[portal-design-programme]]

Addendum (c16bbb9a): (1) Movie round 4 (2026-10-04) rendered unstyled because the :8091 instance had no thematiq; portaliq's look comes only from thematiq, Utrecht buttons take background/colour/padding only from tokens and `templates/site.php` loads tokens only when a theme app is installed (submit button transparent, 0px padding). portaliq #1180 added token-first fallbacks in `css/site-theme.css`. Every demo or recording instance must enable thematiq. (2) The four school sets and zuiddrecht resolved only 116 of the 489 roles the portaliq site reads (example-basisschool all 489); thematiq #1097 (2026-10-05) made `css/public-bridge.css` declare the missing 375. New tokens: `--nldesign-brand-stripe-image` (+`-image-inverse`), `--nldesign-color-accent`/`-accent-light`/`-accent-text` (site reads them as `--thematiq-accent-*`, `--thematiq-badge-*`), `--nldesign-website-border-radius(-large)` (public-bridge only, so the workplace keeps Cunningham 8/12). nextcloud-vue #1316 lets `CnBrandStripe` draw an image; a 14 px motif covers the logo in the 50 px Nextcloud bar, so the stripe is off there for wilgenboom.
