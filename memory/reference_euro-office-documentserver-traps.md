---
name: euro-office-documentserver-traps
description: "Euro-Office (ONLYOFFICE fork) in dev: image tags need a v prefix, data path uses a hyphen, HTML sources lose SVG charts, OCP conversion cannot request PDF/A"
metadata:
  node_type: memory
  type: reference
  hub: hub_platform
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  modified: 2026-10-29T17:47:10.259Z
  visibility: public
---

Verified 2026-10-29 by SIG lane L20. The run notes are in `~/sig-lanes/l20-eurooffice/verification.md`.

- **Image:** `ghcr.io/euro-office/documentserver:v9.3.7`. The tag NEEDS the `v`; `9.3.7` does not exist. The data path inside the image is `/var/www/euro-office/Data`, with a hyphen. JWT is required, and `ALLOW_PRIVATE_IP_ADDRESS=true` is needed to fetch from the nextcloud container.
- **Compose profile:** `eurooffice` (also part of `integrations`), on port 8090. It was proposed in ConductionNL/.github PR #875. Start it alone with `--no-deps`.
- **Nextcloud app:** id `eurooffice` (displayed as "Nextcloud Office", 11.0.6). Do not confuse it with the unrelated `office` overview app. The upstream app registers NO `IConversionProvider`. A provider was built in the fork `ConductionNL/eurooffice-nextcloud` on branch `feat/conversion-provider`. The upstream PR is Ruben's to open.
- **Conversion quality:**
  - DOCX/ODT to PDF works well, and all scripts render.
  - HTML is a poor source: inline SVG is dropped, inline-block layouts stack, and the page defaults to US Letter. Generate ODT/DOCX with PNG charts instead.
  - PDF/A: direct calls give PDF/A-2a/2b/2u, which pass veraPDF. It does not produce PDF/A-3b.
  - OCP `IConversionManager` cannot request PDF/A, because it uses the same MIME type as plain PDF.
  - The PDF `/Title` becomes the conversion key unless the source sets a title.

Related: [[sig-maintainability-thresholds-and-baseline-2026-10]]

**CLI/background trap (2026-10-29):** in a CLI or cron context where the eurooffice app is not loaded, its routes are not built. The signed download link then resolves to the instance root, and the document server converts the Nextcloud LOGIN PAGE into a valid PDF, with no error. 🔑 Call `IAppManager::loadApp('eurooffice')` before building the link, and refuse any link without `/apps/eurooffice/download?`. A MIME/magic check does NOT catch this, because the result is a real PDF. Second trap: the document server caches by conversion key (the etag), so test on FRESH files, or a cached good result hides the bug. The fix is in fork commit 52bdac63. The app's own preview code builds the link the same way, so it may cache login-page thumbnails (upstream bug, unreported).

- 2026-11-09 harvest (session 2d3e1a2d, 27 Oct): background for talks and copy: Euro-Office is the office suite from Nextcloud and IONOS, a fork of OnlyOffice, with XWiki and OpenProject among its partners. OnlyOffice protested the fork and ended its partnership with Nextcloud (April 2026); Nextcloud says attribution notices were added, and no OnlyOffice confirmation that the dispute is settled was found. Sources: heise.de/-11228123, heise.de/-11322160, alternativeto.net news 2026/4.
