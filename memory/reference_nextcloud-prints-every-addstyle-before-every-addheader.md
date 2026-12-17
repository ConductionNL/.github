---
name: nextcloud-prints-every-addstyle-before-every-addheader
description: "Nextcloud emits every Util::addStyle() stylesheet before every addHeader() link, regardless of call order, so a theme layer linked as a header lands after all static stylesheets and reorders the cascade."
metadata:
  type: reference
  node_type: memory
  hub: hub_ui-layer-traps
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

Found in the tq-varcov programme (merged by 2026-10-02) while moving thematiq's runtime CSS (overrides, uploaded token sets) out of the app folder into IAppData. The runtime files are served from an app route (`/runtime/{name}`), so they were linked with `addHeader()` link tags. Nextcloud prints all `addStyle()` stylesheets first and all headers after, whatever order the calls were made in.

Consequence: once one layer in an ordered stack (thematiq: fonts, defaults, set, bridge, theme, overrides, custom CSS, primary-lock) becomes a header, every layer that must come after it also has to be a header, or it now loads before it and loses the cascade. thematiq's `primary-lock` had to move to a header after overrides and custom CSS.

How to check: read the rendered `<head>` order on a live page, not the PHP call order. A unit test that logs `emitStyle()` calls in sequence passes while the browser order is different.

Related: [[a-runtime-file-in-the-app-folder-fails-the-signed-release-integrity-check]]
