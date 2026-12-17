---
name: openbuild-wizard-icon-picker-2026-07-09
description: "OpenBuild create-app wizard icon = CnIconPicker (MDI + full CC0 OpenGemeenten) synthesizing light/dark app-icon SVGs, uploaded post-create. Live-verified; NOT committed."
metadata:
  node_type: memory
  type: project
  originSessionId: d3e74d97-a55b-4745-8ca2-d3d12c5b585e
  hub: hub_programmes
  visibility: public
---

2026-07-09: Replaced the two raw `<input type=file>` icon slots in the OpenBuild create-app wizard (`Step1Basics.vue`) with the shared `CnIconPicker` (nc-vue enriched mode, sources MDI + OpenGemeenten + custom, searchable). Synthesis lives in OpenBuild (user chose "no nc-vue lib publish"), not a lib `emitSvg` prop.

- **Data:** `src/utils/openGemeentenIcons.json` = full CC0 set (250 Regular-style single-path glyphs, viewBox 0 0 48 48) extracted from github.com/OpenGemeenten/Iconenset (`Svg/Regular/`, CC0). `src/utils/iconCatalogues.js` builds `{ mdi: fromMdiJs(@mdi/js), opengemeenten: fromOpenGemeenten(json) }` and exports `resolveAppIcon(value,{dark})`: raw `<svg>` passes through; an mdi export name / OG key → `<svg viewBox><path d fill=?/>` (light `fill="#fff"`, dark no fill). Added `@mdi/js` to deps (was transitive).
- **Attach flow:** picker emits the icon NAME (or raw SVG from the "Upload your own SVG" fallback). `CreateApplicationWizard.onSubmit` → after 201, `uploadIcons()` synthesizes light + dark (dark defaults to the same glyph) and `attachIcon()` POSTs JSON `{name,content}` to OR files#create then `PATCH`es the ref. Wizard body itself does NOT carry the icon. See [[or-object-file-attach-and-patch-contract]].
- One MDI/OG pick yields a correct light(white)/dark(no-fill) pair; live preview boxes in Step1 + Step4Review render `resolveAppIcon`.
- **Two bugs fixed along the way:** (1) OR files JSON/PATCH contract (the wizard AND the detail-page `IconUploadSection.vue` both had multipart+PUT → 400); (2) [[openbuild-app-icon-serving-dark-route-shadow]] (dark icons never resolved).

**Verified live on :8080** end-to-end through the UI (fresh bundle): created "OG Icon Test" → files POST 200 ×2, PATCH 200 ×2 → light serves 48/`#fff`, dark serves 48/no-fill, same glyph. Build resolves nc-vue from node_modules beta.162 (local ../nextcloud-vue is beta.141, doesn't satisfy the `1.0.0-beta.164` range → webpack ignores it).

**State: NOT committed.** Source changes on openbuild branch `feat/github-only-store` (mixed with unrelated pre-existing WIP); js/routes.php deployed to the container only. Test apps left on :8080: "Icon Picker Verify", "Fresh Icon Test", "OG Icon Test". `l10n/en.json` got 8 new keys via `check-l10n --write` (nl not translated).
