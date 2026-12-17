---
name: ncvue-manifest-keys-that-parse-and-do-nothing
description: "index config.rowRoute parsed, validated and did NOTHING; plus the well-in-a-well the \"no header ⇒ no card\" rule forced, and the KPI value that ellipsised instead of its caption"
metadata:
  node_type: memory
  type: reference
  originSessionId: c4ba9dbc-9433-4db6-8844-a3bd295e72c7
  modified: 2026-07-30T18:36:18.147Z
  hub: hub_platform
  visibility: public
---

Three nc-vue defects behind "my manifest looks right but the UI is wrong"
(fixed on the Vue-3 line, PR #564):

**`config.rowRoute` on a `type:"index"` page was inert.** `CnPageRenderer`
derived row-click navigation ONLY from a matching `type:"detail"` page (same
register+schema). An index whose detail surface is a `type:"custom"` canvas —
hermiq GraphIndex → GraphDetail — got rows that were **dead on click and
indistinguishable from a broken table**. The key passed schema validation, so
nothing flagged it. 🔑 Row click does nothing ⇒ check for a *detail-typed* page,
not just the route name. Now `rowRoute` wins over the lookup, and an unregistered
route name is reported by name instead of rejecting into a silent catch.

**"No header" and "no card" were one decision** (`:borderless="!showTitle"`), so
a headerless TILE lost its card entirely — which is exactly why authors drew
their own bordered box inside the grid cell. **That is the origin of the
well-in-a-well** the user objects to. `layout[].borderless: false` now keeps the
chrome on a headerless tile. 🔑 When a widget draws its own card, ask what the
grid refused to draw.

**`CnStatWidget`'s value ellipsised, not its caption.** The value had
`min-width:0; overflow:hidden` while sharing a flex row with an unconstrained
caption, so any caption wider than the tile won and the NUMBER rendered as
`3..`. 🔑 In a KPI tile the decoration gives way, never the figure.

**Bonus (`CnGraphCanvas`)**: a node without `x`/`y` — normal for an imported or
agent-generated graph — produced `undefined + nodeWidth/2` = NaN, so every edge
was `d="M NaN NaN L NaN NaN"` (invisible, one console error per edge per render)
and every node got `left: undefinedpx`, collapsing the canvas. Missing
coordinates now land on a deterministic grid.

⚠️ **Which nc-vue line**: the manifest-driven fleet consumes the npm **`vue3`
dist-tag** (`2.1.0-vue3.x`), published from **`origin/feat/vue-3`** — NOT `beta`
(1.0.0-beta.x, Vue 2) and not the `apps-extra/nextcloud-vue` submodule checkout,
which is the Vue-2 line. Build a consumer against it with
`LOCAL_LIB_PATH=<vue3 worktree>/src npm run build`, and run
`npm run build:validators` in that worktree first or webpack dies on the
gitignored `validateManifestV2.compiled.js`.
