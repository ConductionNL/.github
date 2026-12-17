---
name: nextcloud-34-ignores-an-uploaded-favicon
description: "Nextcloud 34 always regenerates the favicon and touch icon from the instance logo even when a favicon is uploaded; thematiq links the set favicon itself (PR #1408); fixed upstream in 35"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  visibility: public
---

Nextcloud 34's `apps/theming/lib/Controller/IconController::getFavicon()` reads the uploaded favicon and then overwrites the response with one `IconBuilder` renders from `Util::getAppIcon('core')`. That falls back to the instance **logo**. The touch icon does the same. A wordmark logo therefore shows as a squashed wordmark in the browser tab, whatever `favicon` theming holds. Upstream fixed it in **35** (nextcloud/server `1d2b23eed7b`, "preserve uploaded favicon and touch icon", on stable35 only).

Seen 2026-10-26 on :8080 (NC 34.0.0) for Zuiddrecht: `token-sets.json` got `"favicon": "img/logos/zuiddrecht-emblem.svg"` (thematiq #1369), `occ thematiq:theme:set zuiddrecht --sync-core` applied it (`faviconMime` set, `images/favicon` = emblem), and `/apps/theming/favicon` still served the wordmark ICO (90,022 bytes).

**Fix in thematiq (#1408):** `WorkspaceIconListener` adds `<link rel="icon" type="image/svg+xml">` to the active set's `theming.favicon`. App headers print after core's icon links, so the browser uses it.

**Trap while diagnosing:** the workspace `server/` checkout is newer than the container's code. Read `/var/www/html/apps/...` INSIDE the container, not the workspace copy. Also, an Apache graceful reload (APCu) changes nothing here, because the cause is code, not cache.

Related: [[primary-button-scope-repoints-color-main-text]] [[zuiddrecht-pixel-programme]]
