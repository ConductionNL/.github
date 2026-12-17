---
name: petstore-review-fixes-2026-06-27
description: "Pet-store demo review-fix pass — double-title fixed, nc-vue data-widget (image+relation) shipped live via local-alias build, branding/release/tutorial pending"
metadata:
  node_type: memory
  type: project
  originSessionId: 747d1fed-881e-44ae-ba83-8b72e2264ea7
  hub: hub_history
  visibility: public
---

User reviewed the pet-store demo + tutorial and gave a 9-point quality list. Status of fixes (2026-06-27):

## DONE + verified
- **Double-title (#2)** — the v1 renderer reads `showTitle` from the LAYOUT placement (not the widget). `build_manifest.py` now sets `showTitle:false` on the layout entries in `NO_TITLE = {hdr,s_pets,s_owners,s_orders,s_rev,sb_avail,img,lbl,txt,p_hdr,p_label,data,p_files,related}` (loop over dash_l+pet_l). Dashboard + detail now single-title. LIVE (manifest re-saved).
- **Orange OpenBuild item (#5)** — now appears (top-right edit affordance, `CnOpenBuildEditButton`) after the openbuild rebuild.

## CODE SHIPPED (live via build), needs follow-up
- **nc-vue `CnObjectDataWidget`** edits (apps-extra/nextcloud-vue/src/components/CnObjectDataWidget/CnObjectDataWidget.vue):
  - **Image preview (#4)** — added `isImageField`/`rawOf` + `<img class="cn-object-data-widget__image">` in the display template + a style. WORKS (renders `<img>`); the image only fails because DAV 500s (env, see below).
  - **Relation resolution (#3)** — added `relatedLabels` data, a `watch objectData immediate`, `relationProp/isRelationField/relationLabel/resolveRelations` methods (fetch `/api/objects/{reg}/{sch}/{id}` → name/title/firstName+lastName). displayValues uses a ternary `isRelationField ? relationLabel : formatValue`. Currently shows the UUID FALLBACK (8-char+…), so the code runs but `relatedLabels` isn't populating — likely the `watch` needs `deep:true` OR a `mounted()` call (objectData populated before/without a ref-change). FIX: add deep or mounted, then rebuild. (In-browser fetch to the owner URL returns 200 Emma Johnson, so the data path is fine.)
- **Edits done via single-token Edits** (the .vue uses TABS; multi-line space-indented old_strings won't match — anchor on a unique no-leading-whitespace token).

## BUILD/DEPLOY chain (how the nc-vue fix went live)
- openbuild `webpack.config.js` aliases `@conduction/nextcloud-vue` → `../nextcloud-vue/src` ONLY when local version satisfies `^1.0.0-beta.138`. Local was `beta.111` (stale field; code is current — commits from 2026-06-26, merged from beta@140). **Bumped local nc-vue package.json to `1.0.0-beta.141`** to activate the alias.
- `cd openbuild && npm run build` (≈2 min, exit 0, used local nc-vue) → outputs `openbuild/js/openbuild-builder.js`. openbuild is NOT bind-mounted; deploy via `docker cp js/*.js nextcloud:/var/www/html/custom_apps/openbuild/js/` + `chown 1000:1000`.
- Cache-bust: bump `appinfo/info.xml` <version> (0.5.40→**0.5.41**), docker cp, `UPDATE oc_appconfig ... installed_version='0.5.41'`. (NC serves /custom_apps/*.js immutable.)

## PENDING (this review pass)
- **Relation-populate fix** (deep watcher / mounted) + rebuild.
- **App branding (#1)** — `CnAppRoot.vue:43` hardcodes `:app-name="appId"` (="openbuild"); add an `appDisplayName` prop → `effectiveAppName`, and `BuilderHost.vue` (mounts CnAppRoot, has `manifest`) pass `:app-display-name="manifest.name"`. Top-bar ICON is NC chrome (harder).
- **AI UI / Nextcloud Assistant (#5b)** — user says OpenBuild inherits the NC Assistant (floating bottom-right) but it's not showing; investigate (assistant app enabled? AI provider? builder chrome suppressing it). Ollama is configured ([[ollama-qwen-setup]]).
- **nc-vue RELEASE** — user wants a proper nc-vue release after the fixes (for a 24h walkthrough/go-live). Commit the CnObjectDataWidget (+ CnAppRoot) changes + version bump to a branch off **beta**, PR, publish beta.141. Then openbuild `npm install` the new version + rebuild + redeploy for production (the local-alias build is only the dev demo).
- **Tutorial (b)** — no-code UI rewrite (replace curl in steps 6/9/10), a screenshot per step.
- **Widgets doc (b)** — place all ~20 widget types on a demo page, screenshot each, document (only ~3 shown now). Full widget list in [[launchpad-openbuild-widget-parity]] + the investigation: header,label,text,image,divider,tile,stat,stats-block,delta,gauge,chart,object-list,table,data,related,files,metadata,integration,map,menu,links,people,nc-widget.

## RESULTS (verified live, after rebuild + DAV fix)
- **Double-title** FIXED. **Image preview** FIXED (Rex photo renders in the data widget). **Relation names** FIXED for owner ("Emma Johnson") + tags (unique slugs). **Category** still shows its UUID — the `category` slug collides with global Category(427), so the relation fetch `/api/objects/{reg}/category/{uuid}` hits 427 and 404s → falls back to the id. FIX: PATCH pet schema 4309 property `category` `x-openregister-relation.target` from `…/category` to `…/4306` (numeric schema id) so resolveRelations fetches the right table (no rebuild).
- **Render TypeError** (objectData null in displayValues/isValueEmpty/rawOf) FIXED via null guards.
- **Branding**: the document title is now "Pet Store" (CnAppRoot app-name ← manifest.name; added `manifest.name:"Pet Store"` to build_manifest.py). BUT the visible NC top-bar still says "OpenBuild" — BuilderHost mounts CnAppRoot NESTED inside the openbuild NC app, so the OUTER NC top-bar app name is the host app's, not changeable by the nested CnAppRoot. Real fix needs openbuild app-level work (per-route window title / nav), not nc-vue.
- **Orange OpenBuild item (#5)** now appears (edit-in-builder button) after the rebuild.
- **nc-vue RELEASE**: PR **#59** `feat/data-widget-relations-images-branding` (base=beta) = CnObjectDataWidget (relations+images+null-safe) + CnAppRoot (appDisplayName). Local nc-vue bumped to beta.141 for the demo alias build; the PR bumped the beta package.json field 111→112 (CI assigns the real version on merge). When merged+published, openbuild `npm install` the new version + rebuild + redeploy for production (current demo uses the local-alias build, deployed as openbuild **0.5.43**).
- **Build recipe** (works): bump local nc-vue version ≥138 → `cd openbuild && npm run build` (uses `../nextcloud-vue/src` via alias) → `docker cp js/*.js` to served + chown 1000 → bump `info.xml` + DB installed_version (cache-bust).

## (b) DOCS DONE + pushed online (2026-06-27)
- **No-code tutorial rewrite** — steps 6/9/10 rewritten UI-only; ALL curl/bash removed (step 10 keeps the `x-openregister-flows` JSON, framed as schema-editor Configuration paste = declarative config, not code).
- **Per-step screenshots** — every one of the 11 steps now has a real screenshot. Captured live via browser-1 on the rendered app at route `/apps/openbuild/builder/pet-store` (NOT `/pet-store`): step1=OB dashboard+Create app, step2=app-detail register/7-schemas, step3=seeded Pets list, step6=Groups&users/Manage permissions, step7=version picker (Production 0.1.0), step8=LaunchPad "Pets in the store" widget, step9=unified search "Rex" → Files(rex.jpg)+Calendar(vet visit), step11=in-app AI assistant answering. Refreshed dashboard.png hero.
- **All-widgets doc** (`openbuild/docs/widgets.md`) — went from ~1 to **12** widget screenshots: a Gallery (dashboard composite shows ~9 widgets, detail composite shows ~4) + per-widget close-ups (object-list, stat, chart/donut, gauge, delta, header, image, text) element-captured via `.cn-widget-wrapper >> nth=N`. Screenshots in `openbuild/docs/static/screenshots/widgets/`.
- **PUSHED (online for review):** tutorial → conduction-website **PR #24** branch `tutorial/openbuild-no-code` (b979f91..9b5227c, merges→development); widgets doc → openbuild **PR #87** branch `docs/refresh-widget-screenshots` (b7e07e0..8587518, merges→documentation). Pushed via isolated `--depth 1` token clones in scratchpad (bind-mount conduction-website is on protected `development`; apps-extra/openbuild working tree is on unrelated `ci/phpcs-cleanup` so don't commit there). NOT merged — left as PRs for review.
- GOTCHAS: OB walkthrough dialog re-appears every page load (`.cn-walkthrough`+`.cn-walkthrough__dim` intercept clicks) — remove via `document.querySelectorAll('.cn-walkthrough,.cn-walkthrough__dim,[aria-label="Walkthrough"]').forEach(el=>el.remove())`. browser screenshots save to apps-extra ROOT (MCP cwd), move to images dir after. Docusaurus academy needs `import xImg from './images/x.png'` + `<img src={xImg}/>` (relative src doesn't load).

## TOP-BAR BRANDING + walkthrough-free shots (2026-06-27, later)
- **App-level top-bar branding** — virtual apps rendered at `/apps/openbuild/builder/{slug}` showed the host **OpenBuild** name+icon in NC's server-rendered top-bar (no supported per-app API). FIX in `openbuild/src/builder.js`: new `brandTopBar(appName, slug)` patches `.app-menu__current-app-name` (text), `.app-menu__current-app-icon` (src→`/apps/openbuild/icons/{slug}-dark.svg`, white variant, onerror→light `/icons/{slug}.svg`) + the `[aria-label^="Open apps menu, currently in"]` trigger, kept in sync with a `MutationObserver` on `header#header` (idempotent apply() = no loop). Called right after the existing `document.title` set. Verified live: top-bar reads **Pet Store** + paw. → openbuild **PR #90** branch `feat/virtual-app-topbar-branding` (base=development, 0.5.40→0.5.41). NOT merged (code PR, awaits review).
- **Broken paw glyph** — banner header-widget title was `"🐾 Pet Store"`; the emoji rendered as a tofu box in the deployed font. Dropped the emoji → `"Pet Store"` in `build_manifest.py` (scratchpad) + re-saved manifest (runtime data, not repo code — nothing to commit). The app's real paw icon now shows in nav + top-bar instead.
- **Walkthrough in screenshots** — the OpenBuild product tour (`CnWalkthrough`, ADR-043) re-appears on every openbuild-SPA page load. It's gated by `localStorage['cn-walkthrough-seen:{appId}']` < manifest version (set in `CnAppRoot.onWalkthroughComplete`; read in `walkthroughSeenVersion` computed). To suppress for clean captures: `localStorage.setItem('cn-walkthrough-seen:openbuild','999.0.0')` before load (rendered virtual apps `openbuild-{slug}` have no walkthrough block, so only the openbuild SPA shots — step1/2/6/7 — were affected). Re-captured ALL shots clean and re-pushed PR #24 + #87.
- DEPLOY GOTCHA: `occ maintenance:repair` left NC in **maintenance mode** (503 on all pages) — clear with `occ maintenance:mode --off`. Deep-link reloads of `/builder/{slug}/pets/{id}` sometimes mount blank (top-bar reverts to OpenBuild, empty content) — reload the `/builder/{slug}/` root instead (mounts cleanly). Local deploy bumped to **0.5.46** (cache-bust); development/PR is 0.5.41.

## TOP-BAR ICON + flash fix (2026-06-27, follow-up to PR #90)
- **Icon was a cube, not the paw**: `/apps/openbuild/icons/{slug}-dark.svg` returns a generic WHITE CUBE fallback when no dark variant is uploaded (IconController doesn't 404, so the onerror→light fallback never fired). The real paw is the LIGHT icon `/icons/{slug}.svg` (blue `fill=#21468B`). FIX in `builder.js brandTopBar`: use the light icon + `iconEl.style.filter='brightness(0) invert(1)'` → white paw on the coloured header. Don't use the -dark endpoint.
- **Load flash** (top-bar briefly showed "OpenBuild"): added an EARLY `brandTopBar(humaniseSlug(slug), slug)` call at the top of `boot()` (before the manifest await), refined later by `brandTopBar(manifest.name, slug)`. Refactored to module-level `topBarBrand` state so both passes share ONE MutationObserver (no duplicate observers). `humaniseSlug('pet-store')→'Pet Store'`. → PR #90 updated (commit 77f48489).
- **Management screens correctly show "OpenBuild"**: tutorial steps 1/2/6/7 (Create app, design data model, permissions, release version) are OpenBuild builder/management surfaces → top-bar SHOULD say OpenBuild. Branding (paw + app name) only applies to the RENDERED app at `/builder/{slug}` (dashboard, lists, detail, search, AI). This is correct UX, not a bug — explained to user.
- Local deploy now **0.5.47**; PR #90 stays 0.5.41. Re-captured rendered shots (paw) → PR #24/#87 updated.
- **:3200 docusaurus preview** (`docusaurus start`, conduction-website) does NOT hot-reload `cp`-overwritten images on WSL bind mounts — must restart: `fuser -k 3200/tcp; rm -rf .docusaurus node_modules/.cache; setsid bash -c 'exec node node_modules/.bin/docusaurus start --port 3200 --host 0.0.0.0 --no-open >LOG 2>&1' </dev/null & disown` (plain `nohup … &` inside a harness background task gets killed on wrapper exit — use setsid+disown in a FOREGROUND Bash call). New image emitted with a fresh content-hash filename → confirms refresh.

## STILL PENDING for go-live
- category relation-target fix (data PATCH, above).
- outer top-bar app name + icon (openbuild app-level).
- AI Assistant (#5b) not showing — investigate.
- nc-vue PR #59 merge+publish, then openbuild consume + rebuild for prod.
- **(b)** no-code tutorial rewrite (UI steps, screenshot per step) + all-widgets doc.

## ENV ISSUE (FIXED this pass)
**DAV reads 500'd instance-wide** — root cause `Sabre\DAV\Xml\Service::$elementMap must be array` (openregister bundled `sabre/xml` shadowing core). FIXED by symlinking `custom_apps/openregister/vendor/sabre/{xml,uri,vobject}` → `/var/www/html/3rdparty/sabre/*` + `docker restart`. All DAV/images 200 again. (Recurring fragile-env fix.)

## ORIGINAL ENV NOTE (superseded above)
- **DAV reads 500 instance-wide** (even `/remote.php/dav/files/admin/Nextcloud.png` 500s; files exist on disk). Known fragile-env (OR file-hook / vendor-shadow / AnnotationNotifier deprecation throwing). A `docker restart nextcloud` did NOT clear it. This is why pet photos + the dashboard hero show broken. Needs the recurring env recovery ([[env-churn-decidesk-corruption-2026-06-13]] / vendor-symlink fixes), separate from the pet-store work.

See [[petstore-demo-and-openbuild-tutorial]] + [[openregister-flows-and-mcp-appbuilding]].
