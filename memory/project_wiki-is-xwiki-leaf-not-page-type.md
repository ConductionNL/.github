---
name: wiki-is-xwiki-leaf-not-page-type
description: "Wiki belongs in the xwiki leaf integration, not an app-owned type='wiki' manifest page backed by register/schema"
metadata:
  node_type: memory
  type: project
  originSessionId: 7db20e0b-d0dc-4a07-8a8c-f3e57370a49d
  hub: working-style
  visibility: public
---

2026-05-26: Architectural direction from Ruben — an app should **not** have its own wiki, let alone store wiki content in its own database (register/schema). Wiki = the **xwiki leaf integration** (CnXwikiPagePicker / CnXwikiPageCreate, external, routed via OpenConnector).

**Why:** A built-in `type:'wiki'` manifest page type (manifest-wiki-page-type / manifest-wiki-stabilise) that renders a markdown article from an app's own register/schema is the wrong model — wiki content shouldn't live in the app DB.

**DONE (2026-05-26): the `type:'wiki'` page type was fully removed.** #445 closed. nc-vue#448 (→beta) deleted CnWikiPage + CnWidgetWikiRenderer + the `wiki` page-type enum/validator/schema/pageTypes/builtInWidgets entries (kept the shared `cnRenderMarkdown` + the xwiki integration leaf). pipelinq#565 (→development) removed the app-owned Kennisbank (menu + 5 pages incl. the last `type:'wiki'` page, the ArticleDetail view + registrations, the orphaned store). hydra#337 (→development) synced the canonical specs (adr-024, specs/manifest-v2, adr-036) — `wiki`/`wiki-renderer` dropped from the page-type enums/tables/built-in set so team-architect/app-apply/app-verify no longer treat it as valid. So: do NOT generate `type:'wiki'` pages anywhere; wiki = xwiki leaf.

**Detail sidebarTabs (resolved, related lesson):** in v2 a sidebar widget's `tabGroup` is **self-declaring** — the `liftSidebarTabWidgets` CLI transform lifts `config.sidebarTabs[].widgets[]` to `slot:"sidebar"` widgets with `tabGroup: tab.id` and then strips `sidebarTabs`. So an "orphan" tabGroup is the designed post-lift state, NOT a bug. `validateManifestV2` runs only the `sidebarTabs[]` shape check, never the v1 cross-ref. Lesson: before enforcing a cross-reference rule, check whether the migration/transform deliberately removes the referenced declaration. Related: [[no-mock-fixes-real-functionality]].
