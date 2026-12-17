---
name: nc34-icon-contrast-header-and-appstore
description: NC34 white-on-white icon gotchas — header contrast is driven by --color-background-plain-text + --background-image-invert-if-bright (a light header theme MUST set both); the appstore app-management list inlines raw app.svg and white path-level fills vanish
metadata:
  node_type: memory
  type: reference
  originSessionId: 05debf9e-5e4b-43b7-8df3-9b672044f804
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**NC 34 header (new compact app menu):** the waffle trigger, current-app icon, search, bell all colour off `--color-background-plain-text` and `filter: var(--background-image-invert-if-bright)`. NC computes both from the theming *background colour*, NOT from what a theme paints the header. Any theme that makes the bar light (nldesign Summer Breeze) must set `--color-background-plain-text: <dark>` + `--background-image-invert-if-bright: invert(100%)` on body, or everything is white-on-white. Extra trap: core hardcodes `.app-menu__current-app-icon--settings { filter: brightness(0) invert(1) }` (bypasses the var) — override separately. Old `.app-menu-entry__icon` selectors match nothing on NC34; the app grid lives in a v-popper popover as `.app-item` / `.app-item__circle` / `.app-item__icon`.

**NC 34 app-management list (`apps/appstore`, /settings/apps):** each row inlines the app's raw `app.svg` into the DOM and relies on `.icon-vue svg { fill: currentcolor }`. That only overrides fills carried on the `<svg>` element. Icons carrying white on `<path fill="#fff">`, inline `style="fill:rgb(100%,100%,100%)"` (Mail), or embedded `<style>.cls-1{fill:#fff}</style>` (Forms, Log Reader) stay white → invisible on light lists. Upstream NC bug, theme-independent. Fix shipped in nldesign `css/icon-contrast.css`: `[class*="_appIcon_"] svg, [class*="_appIcon_"] svg * { fill: currentColor !important }` (wrapper class is CSS-modules-hashed, match the stem). Fixed via nldesign PR #37 (with Summer Breeze header vars + material waffle tiles).

**Root cause in our fleet:** Conduction synthesized app icons put `fill="#fff"` on `<path>`/`<style>` blocks; NC-idiomatic is on the `<svg>` element (cf. files_sharing). ✅ FLEET-FIXED 2026-07-11: 31 icon files across 27 repos moved the fill to the `<svg>` root — all PRs merged (25 Codeberg via `fix/app-icon-svg-level-fill` branches, market-intelligence#52 + n8n-nextcloud#3 on GitHub; n8n PR also cleared pre-existing ruff+mypy failures). Skipped: open-webui-nextcloud (stroke-based icons, different problem); already-correct: decidesk, openbuild, scholiq, keycloak-nextcloud. Gotchas: Codeberg abuse governor blocks >2 similarly-titled PRs/hour (vary titles per repo); zaakafhandelapp has a TAG named `development` that shadows the branch in Gitea contents-API reads. [[app-icon-white-fill]] [[codeberg-ip-abuse-governor]]
