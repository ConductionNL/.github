---
name: nextcloud-35-apps-render-under-content-vue-not-content
description: "On Nextcloud 35 the Files root (and other Vue apps) is #content-vue.app-<id>, not #content.app-<id>: a theme rule written for #content silently never matches; write :is(#content, #content-vue)"
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  visibility: public
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-18T03:16:41.797Z
---

18 Dec 2026, found by the build-officeeu-set lane on thematiq#3565: thematiq's `css/token-overrides/officeeu.css` styled Files with selectors starting at `#content.app-files`. On Nextcloud 35 the Files app mounts on `#content-vue.app-files`, so none of those rules matched and the Office EU Files look was simply absent, with no error. The token-set gate's regex only knew the `#content` spelling, so it did not see the rules as app selectors either.

**Rule:** a selector for a Nextcloud app root is written `:is(#content, #content-vue).app-<id>`, as the shared workplace sheets already do (`css/workplace-apps/*.css`). Gates and audits that look for app-root selectors must match both spellings.

**How to apply:** when a theme rule "does nothing" on Nextcloud 35, check the app root's id in the real DOM before anything else. Related: [[boards-for-restyled-apps-follow-the-real-dom]].
