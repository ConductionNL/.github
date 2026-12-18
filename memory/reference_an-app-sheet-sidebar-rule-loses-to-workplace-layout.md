---
name: an-app-sheet-sidebar-rule-loses-to-workplace-layout
description: "thematiq's workplace-layout.css styles the Nextcloud sidebar as :is(#content,#content-vue) #app-sidebar-vue (specificity 2,1,0); a css/workplace-apps/<app>.css rule without #app-sidebar-vue silently loses, and so does a token only it reads"
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  visibility: public
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-18T03:38:25.819Z
---

18 Dec 2026, found by the build-officeeu-set lane on thematiq#3565: the Office EU Files sidebar title (18px 600 navy) did not apply. `css/workplace-apps/files.css` set it with a selector of specificity (1,2,1), while `css/workplace-layout.css` styles the sidebar inside `:is(#content, #content-vue) { & #app-sidebar-vue { ... } }`, which is (2,1,0). The app sheet lost without any error, and a token override read only by that losing rule changed nothing either, so "the token is set" proved nothing.

The same lane found the opposite case: a shared light-workplace rule for Files rows and icons also hit the grid view and squashed every grid tile to 54px for every light-workplace set (Conduction included). It was narrowed to the list view with `:where`.

**Rule:** an app sheet rule for the sidebar includes `#app-sidebar-vue` (or the shared rule lowers its specificity with `:where`). When a style "does nothing", probe the element's computed style in the browser and look for the winning rule (DevTools CSS.getMatchedStylesForNode), not the token's value.

Related: [[nextcloud-35-apps-render-under-content-vue-not-content]], [[thematiq-sets-inherit-and-stay-token-first]].
