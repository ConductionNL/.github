---
name: ncvue-icon-browser-url-icon-injection
description: "CnIconBrowser url-icons (NL Design sets) had no injection channel, so they could never appear in widget config forms; fixed with cnIconUrlGroups + lazy RVO"
metadata:
  node_type: memory
  type: reference
  originSessionId: 0636a502-1c54-4b60-a79a-4e1d23324e7e
  hub: hub_platform
  visibility: public
---

**nc-vue icon surfaces have TWO catalogue channels, and only one had an inject.**

- `icons` (MDI / path catalogue) ← prop, or `provide: cnIconCatalogue`.
- `urlIcons` / `urlIconGroups` (image-URL sets, incl. the bundled NL Design sets) ← **prop only, until 2026-07-12**.

The six widget config forms (`CnStatWidgetForm`, `CnDashTileWidgetForm`, `CnLinksWidgetForm`, `CnLinkButtonWidgetForm`, `CnQuicklinksWidgetForm`, `CnDeltaWidgetForm`) render `<CnIconBrowser :value :label>` with no icon props, several levels deep inside `CnAddWidgetModal`. **So the NL sets could never appear in a widget's icon picker in any app** — the symptom being "I'm missing the OpenGemeenten icons". Even LaunchPad, which provides `cnIconCatalogue`, only got MDI through.

Fixed in nc-vue **PR #162** (`feat/icon-browser-nl-sets` → beta): added a `cnIconUrlGroups` inject mirroring `cnIconCatalogue`, **defaulted to the NL sets** so consumers need zero wiring. Opt out by providing an empty `cnIconUrlGroups` (an empty *prop* can't opt out — its default is already `[]`).

**Icon-set sizes** (these drive every bundling decision): RVO **1164 icons / 1.9MB**, OpenGemeenten **257 / 330KB**, Den Haag **70 / 75KB**. RVO is 78% of the pack.

**Lazy loading works** because rollup emits chunked ESM (`dir: dist/esm` + `preserveModules`) and `package.json` `module` points at `dist/esm/index.js` (fixed in #159 — before that it named a file the build never emitted, which would silently route consumers to the single-file CJS build with `inlineDynamicImports: true` and kill every lazy chunk). A group may declare `load: () => Promise<icons>` instead of `icons`; `src/icons/nlDesignGroups.js` uses that to defer RVO. **Keep `nlDesignGroups.js` free of any static `./rvo.js` import** — the `src/icons/index.js` barrel statically imports all three sets, so anything touching the barrel pulls the full 2.3MB.

**Gotchas found live:**
- **Distinct icons share byte-identical SVG payloads** (`rvo-bestelbus`/`rvo-bus`, `og-paspoort`/`og-paspoortinternationaal`). Keying grid cells by `url` → Vue "Duplicate keys detected". Key by `id` (unique in all three sets). Affects the eager Gemeente set too, not just RVO. jsdom did NOT catch this; the real browser did.
- Picked url-icons are self-contained `data:image/svg+xml` URIs and `isCustomIconUrl()` accepts `data:`, so **an icon picked in one app renders in every app** regardless of which catalogues that app bundles. The catalogue is only needed to *browse*, never to *render*. So a set being pickable in only some apps is a mild asymmetry, not a portability break.

Related: [[ncvue-fix-needs-every-consumer-rebuilt]], [[ncvue-cnmapwidget-barrel-and-lazy-chunk]], [[ncvue-app-lib-resolution-and-beta-publish]].
