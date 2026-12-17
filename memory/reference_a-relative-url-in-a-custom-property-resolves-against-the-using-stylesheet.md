---
name: a-relative-url-in-a-custom-property-resolves-against-the-using-stylesheet
description: "A relative url() in a CSS custom property resolves against the stylesheet that uses the variable, not the one declaring it, so a token file's relative --nldesign-emblem-url 404ed in launchpad; declare it absolute"
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: 2c393fa6-b083-4fcb-9985-382f4ff4fbd2.md
  harvest_run: 2026-11-04-0855
  visibility: public
---

Seen 26 Oct 2026 on :8080. thematiq #1412 added a relative `--nldesign-emblem-url` to `css/tokens/zuiddrecht.css`. The file exists at that relative path, but launchpad's header showed no emblem: the url resolved against launchpad's stylesheet, to `/img/logos/...`, and 404ed.

**Fix (thematiq #1414):** `lib/Service/LogoLayerService.php` declares `--nldesign-emblem-url` as an absolute url for every set that ships `img/logos/<set>-emblem.svg`, beside the logo and login watermark. Do not put relative image urls in token files.

**Diagnose:** `getPropertyValue('--x')` returns the raw string, so it proves nothing about the target. A status 200 on a guessed url proves little either, since Nextcloud can answer it with another page. Set the variable as a `background` on a test element, read the resolved computed url, then check that url returns an image.

Related: [[nextcloud-34-ignores-an-uploaded-favicon]] [[primary-button-scope-repoints-color-main-text]]
