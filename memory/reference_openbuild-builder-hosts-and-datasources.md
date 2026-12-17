---
name: openbuild-builder-hosts-and-datasources
description: OpenBuild has TWO builder hosts; in-app pages editor needs dataSources; dev browser-cache gotcha
metadata:
  node_type: memory
  type: reference
  originSessionId: 39446077-811b-46ad-9b7f-2e046215a083
  hub: hub_platform
  visibility: public
---

**Two builder hosts** render a virtual app in edit mode — a fix often needs BOTH:
- `/apps/openbuild/builder/{slug}` → `templates/builder.php` → `openbuild-builder.js`
  (entry `src/builder.js`) — STANDALONE runtime that mounts `CnAppRoot` **directly**
  (`h(CnAppRoot, {...})`), NOT via BuilderHost. This is the URL users hit.
- The in-SPA builder view = `src/views/BuilderHost.vue` (`BuilderHostView` in
  registry.js), served by `openbuild-main.js`. Mounts a nested CnAppRoot.
Grep-trap: BuilderHost's method (module-level fn) gets minified; the `builder.js`
copy lands in openbuild-**main**.js, so a fix to BuilderHost alone won't appear in
openbuild-builder.js. Confirm which bundle the route loads (`Util::addScript`).

**In-app pages editor register/schema pickers (ADR-041):** nc-vue `CnPageTreeRow`
renders Register/Schema as `NcSelect` only when the injected `cnDataSources`
(`{registers:[{value,label,schemas:[{value,label,columns}]}]}`) is non-empty;
else free-text `NcTextField`. `CnAppRoot` provides `cnDataSources` from its
`dataSources` prop. Builder hosts must fetch it:
`GET /apps/openregister/api/registers/{register}/schemas` → `{results:[{slug,title,properties}]}`;
columns = `Object.keys(properties)`. Registers come from manifest `pages[].config.register`
(fallback `registerSlugForApp(slug, versionSlug)`). Fixed both hosts: openbuild PR #95 +
nc-vue PR #71.

**Empty-page edit button:** a new `custom` page with no `component`/body-widget rendered
NOTHING in `CnPageRenderer` → no chrome → no "Edit with OpenBuild" button → unbuildable.
Fix (nc-vue PR #71): CnPageRenderer renders a builder empty-state with
`CnOpenBuildEditButton` when `hasRenderableBody` is false; `CnOpenBuildEditButton`
now offers "Add widget" on a blank custom page (`isEmptyBodyPage`). Menu ≠ pages —
do NOT auto-add menu entries on page create (user rejected that).

**LIVE openbuild is served from `apps-extra/openregister/custom_apps/openbuild/`**, NOT
your dev repo `apps-extra/openbuild/`. openbuild is NOT bind-mounted (unlike pipelinq,
docudesk, procest…); it falls under the catch-all `openregister/custom_apps → /var/www/html/custom_apps`.
So `npm run build` in apps-extra/openbuild writes js the container NEVER serves. To test
live: build, then `cp js/openbuild-{builder,main}.js ../openregister/custom_apps/openbuild/js/`.
Wasted ~an hour not checking `docker inspect` mounts first — ALWAYS confirm the served path.
Build against local nc-vue needs its package.json version to satisfy openbuild's
`@conduction/nextcloud-vue` range (bump temporarily, e.g. beta.141→beta.144, else webpack
prints "Ignoring local … does not satisfy" and builds node_modules).

**Cache-bust that WORKS here:** the Playwright MCP browser pool SHARES an HTTP disk cache
(a "fresh" browser doesn't help), and openbuild CANNOT version-bump (info.xml/installed_version
bump → migration-gated **503** via `<repair-steps>`). The reliable bust is CDP via
`browser_run_code_unsafe`: `const c=await page.context().newCDPSession(page); await c.send('Network.clearBrowserCache'); await c.send('Network.setCacheDisabled',{cacheDisabled:true});`
then `page.goto(...)` IN THE SAME code block (setCacheDisabled doesn't survive a separate
navigate tool call). See [[nc-immutable-cache-bust]], [[app-served-paths]],
[[launchpad-mydash-deploy-mismatch]], [[ncvue-config-token-currency-crash]].
