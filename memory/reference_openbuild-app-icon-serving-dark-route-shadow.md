---
name: openbuild-app-icon-serving-dark-route-shadow
description: "OpenBuild dark app icons never resolved: /icons/{slug}.svg route shadowed /icons/{slug}-dark.svg (greedy {slug} captured the -dark suffix). Fixed by registering the dark route FIRST."
metadata:
  node_type: memory
  type: reference
  originSessionId: d3e74d97-a55b-4745-8ca2-d3d12c5b585e
  hub: hub_gates-defects-behind-green
  visibility: public
---

OpenBuild serves per-app icons via `IconController`: `GET /apps/openbuild/icons/{slug}.svg` (light) and `.../{slug}-dark.svg` (dark), backed by `IconService` fallback chains (light: `icon.ref` → `/img/app.svg`; dark: `iconDark.ref` → `icon.ref` → `/img/app-dark.svg` → `/img/app.svg`).

**Pre-existing bug (fixed 2026-07-09):** in `appinfo/routes.php` the light route `/icons/{slug}.svg` was registered BEFORE `/icons/{slug}-dark.svg`, and `{slug}` (`[a-z0-9][a-z0-9-]*[a-z0-9]`) matches a trailing `-dark` too. NC/Symfony picks the first matching route, so `GET /icons/foo-dark.svg` matched the LIGHT route with `slug="foo-dark"` → no such app → `fetchApplication` null → served the `/img/app.svg` filesystem fallback. So **dark icons never resolved for any app**, regardless of `iconDark.ref`. (The in-code comment even had the reasoning backwards — it worried about dark shadowing light.) Fix: list the dark route FIRST; a plain `{slug}.svg` still only matches light. Symptom that pinned it: dark served a 24-viewBox `fill="#fff"` 417-byte SVG (the app.svg fallback) even when `iconDark.ref` pointed at a known-good attached file.

Backend change → redeploy `routes.php` into the container (openbuild is NOT bind-mounted, see [[openbuild-deploy-path-and-cachebust]]) AND `apache2ctl -k graceful` to drop the mod_php **opcache** (the container runs apache2 -DFOREGROUND with mod_php; editing the deployed routes.php isn't enough until opcache re-reads).

App-icon fill convention still applies: light glyph = `fill="#fff"` (dark header), dark glyph = no fill (light bg) — see [[app-icon-white-fill]]. The wizard synthesizes both from one MDI/OpenGemeenten pick.
