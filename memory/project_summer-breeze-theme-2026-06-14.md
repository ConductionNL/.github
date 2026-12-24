---
name: summer-breeze-theme-2026-06-14
description: Summer Breeze airy theme built into nldesign app; env state change (nldesign enabled + token_set switched)
metadata:
  node_type: memory
  type: project
  originSessionId: 88a085de-3f77-43d2-9017-0c88bc7aeb14
  hub: hub_programmes
  visibility: public
---

2026-06-14: Built **Summer Breeze**, a soft/airy light-blue NC-wide design system in the `nldesign` app, generalising the Acato `docudesk` look (Inter font, 16-20px radii, soft cool shadows, pastel `--color-*-light` badges, pale-blue gradient nav). Self-contained `--summer-*` token namespace (does NOT reuse the government `nldesign` stylesheets, which strip shadows/sharpen corners). Files: `css/tokens/summer-breeze.css`, `css/systems/summer-breeze/{fonts,theme,element-overrides}.css` + Inter woff2, entries in `design-systems.json` + `token-sets.json`, doc `docs/features/summer-breeze.md`. Tier 1 (theme-only, no nc-vue changes) DONE + verified live on stock Files + Dashboard. Tier 2 (make `nextcloud-vue` natively capable: `--cn-card-shadow*` vars, sliding-thumb `CnViewToggle`, first-class pastel `CnStatusBadge`) is WRITTEN UP in the doc, NOT implemented.

**Per-app theming toggle SHIPPED** (commit c15b680 on origin/development): implemented the `per-app-theming-toggle` OpenSpec fully — `AppThemingService` (`disabled_apps` appconfig JSON, request-path app-id resolver, protected ids nldesign/settings/theming), boot guard in `Application::injectThemeCSS()` (skips ALL addStyle when excluded, fails open), `GET/POST /settings/app-theming`, "Theming per app" admin checkbox section, unit tests (29/29 green), gate-19 e2e spec, docs + en/nl/de/fr/es/it strings. PHPCS/PHPMD/Psalm clean on lib/. **decidesk is excluded live** (`occ config:app:set nldesign disabled_apps '["decidesk"]'`) — that was the user's fix: decidesk renders stock NC while the rest stays Summer-Breeze themed. Why decidesk looked "overwritten": enabling nldesign themes every app globally + there was no per-app exclusion until this change.

**ENV STATE CHANGED during verification** (localhost:8080 `nextcloud` container): `nldesign` app was **DISABLED** and `token_set=demodam` before. I ran `occ app:enable nldesign` + `occ config:app:set nldesign token_set --value summer-breeze` and left it active so the user can evaluate. Revert: `occ config:app:set nldesign token_set --value demodam` (and optionally `occ app:disable nldesign`).

GOTCHA: `/custom_apps/nldesign/` is bind-mounted to `apps-extra/nldesign/` (edits are live), but NC serves app CSS with a `?v=<appversion>` query, so edits within the same version are **browser-HTTP-cached** — a plain reload shows stale CSS. Force-fetch with a cache-bust query to verify (not a deploy mismatch). See [[gate19-live-verify-deploy-reality]].

Verification near-miss: nldesign was disabled, so my first "it works" screenshots were a FALSE POSITIVE (docudesk's own Acato CSS + NC wavy bg showing through the translucent sidebar looked like the theme). Always confirm the themer app is ENABLED (`occ app:list`) before trusting live theme verification.
