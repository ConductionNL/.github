---
name: app-image-url-custom-apps
description: Hardcoded /apps/<app>/img/ URLs 404 when app served from custom_apps; use IURLGenerator::imagePath
metadata:
  node_type: memory
  type: reference
  originSessionId: 39446077-811b-46ad-9b7f-2e046215a083
  hub: hub_platform
  visibility: public
---

In the dev instance the apps are served from the `custom_apps` mount, so
`/apps/launchpad/img/x.png` and `/index.php/apps/launchpad/img/x.png` **404**
— only `/custom_apps/launchpad/img/x.png` resolves. Any code that hardcodes
`/apps/<app>/img/...` for a bundled asset renders a broken image here (works
only where the app is under the default apps dir).

Fix: resolve via `\OCP\IURLGenerator::imagePath('<app>', 'file.png')`, which
carries the app's real web prefix regardless of install location. Done for
launchpad default tile logos (Conduction + Sendent) in `DashboardService`
(Codeberg PR #124, branch off `development`).

Stored dashboard tile data can't call imagePath — for live data just store the
working `/custom_apps/launchpad/img/...` path. See [[launchpad-mydash-deploy-mismatch]].
