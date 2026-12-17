---
name: text-widget-markdown-and-unified-modal
description: "launchpad text widget now uses nc-vue's existing CnMarkdownEditor + unified add/edit modal (one modal, content+formatting+chrome)"
metadata:
  node_type: memory
  type: reference
  originSessionId: f3a1fe63-be5a-4305-b0f1-e8e204a3bca0
  hub: hub_platform
  visibility: public
---

**nc-vue ALREADY HAS a markdown editor: `CnMarkdownEditor`** (committed c666b626, exported from barrel) — self-contained (own toolbar + live preview via `cnRenderMarkdown`, edit/split/preview modes), **NO @kangc/v-md-editor dependency, no global registration**. Reuse this, don't pull opencatalogi's v-md-editor (which needs the dep + `Vue.use` global registration + highlight.js + github theme). opencatalogi's `src/components/MarkdownEditor.vue` wraps `@kangc/v-md-editor`; nc-vue's is the better dependency-free option.

**Done 2026-06-22:**
- nc-vue `CnTextWidgetForm`: markdown mode now renders `<CnMarkdownEditor>` (was a bare `<textarea>`); raw-HTML mode keeps the textarea. Pushed **beta ba13d988**.
- launchpad **unified add/edit widget modal** (dev d5f02354): the per-widget edit COG (`WidgetWrapper @edit`) was calling `openStyleEditor` (the generic "Customize widget" CnWidgetStyleEditorModal — title/bg/icon only, NO content) → so you literally couldn't edit a text widget's text via the cog. Fixed: `@edit="handleContextMenuEdit(item)"` — the existing type-aware dispatch opens the SAME `AddWidgetModal` as Add for any registry widget with a `form` (text/label/image/…); stock NC widgets/tiles (no form) still fall through to the style editor. Added an **Appearance section** to `AddWidgetModal` (Show title / Custom title / Background `NcColorPicker` / Icon `CnIconPicker` + `uploadDataUrl` from resourceService) so the one modal carries chrome + content + formatting (align/fontsize/color already lived in CnTextWidgetForm). Chrome persists via `updateWidgetPlacement(id, {content, showTitle, customTitle, customIcon, styleConfig:{backgroundColor}})` on edit (same shape as the legacy `onStyleSaved`); on create, `addWidgetToDashboard` now RETURNS the created placement so a follow-up `updateWidgetPlacement(created.id, chromePatch)` applies chrome to new widgets. Live-verified: add+edit both open one modal with markdown editor + Appearance; text widgets render markdown (marked) in the card.

GOTCHA reminder (cost rebuilds): launchpad webpack aliases `@conduction/nextcloud-vue`→`../nextcloud-vue/src` — see [[ncvue-dashboard-chrome-and-build-alias]]; nc-vue src changes must be in the MAIN repo working tree for launchpad builds (I keep editing in a beta worktree + `git checkout <sha> -- <file>` into main).
