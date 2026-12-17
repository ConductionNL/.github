---
name: ncvue-manifest-app-ui-gotchas
description: "Reusable gotchas building nc-vue manifest-driven app UIs (index kind, tools endpoint, NC local-address guard, setup* gitignore)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4bab192c-7322-425b-9b06-72d2f35d21ae
  hub: hub_platform
  visibility: public
---

Building UI on the `@conduction/nextcloud-vue` manifest-driven app shell (`CnAppRoot` + `src/manifest.json` + `src/registry.js`), learned on hermiq (0.1.38, [[hermiq-nextcloud-hermes-port]]):

- **Default landing page = the manifest page whose `route` is `"/"`.** To change the default, swap which page has `route:"/"` (not a `defaultRoute` key). Menu order is the `menu[].order` int. `main.js` catch-all redirects unknown paths to `/`.
- **`type:index` pages auto-fetch from `/apps/openregister/api/objects/{register}/{schema}`.** So a resource that ISN'T register/schema objects (OpenRegister **agents** are their own resource at `/apps/openregister/api/agents`; hermiq **skills** go through a thin controller) can't be a native index page. To still get the index-page LOOK + keep bespoke actions, render `CnDataTable` directly in a `type:custom` view with `:columns` + `:rows` (+ scoped slots `#row-actions`, `#column-<key>`). `CnWidgetObjectTable` does NOT forward scoped slots (it's `v-bind="$props"`), so use `CnDataTable` (both are exported from the lib). rowKey default `'id'`.
- **OpenRegister `/api/agents/tools` returns a keyed MAP** `{"opencatalogi.cms": {name,description,app,icon}, …}`, NOT an array — a naive `toList()` returns `[]` (this silently broke the agent tool-picker). Normalise with `Object.entries(results).map(([id, t]) => ({id, ...t}))`; the map KEY is the tool id agents reference a tool by (persist the id as the picker value, show `name` as the label).
- **NC `IClientService` blocks local/loopback hosts** ("Host … violates local access rules") — so a server-side probe of a local Ollama (`host.docker.internal:11434`) fails. Opt a single request past the guard with `$client->get($url, ['nextcloud' => ['allow_local_address' => true]])`. Pair it with a host allow-list to avoid SSRF. (OR's LLPhant reaches Ollama via a raw Guzzle client, bypassing the guard entirely.)
- **`.gitignore` has `**/setup*`** (for setup scripts) — it silently swallows any source file named `setup*` (e.g. `src/api/setup.js`). `git add` warns but a scripted `git add <list>` still drops it → the commit ships a view importing a never-tracked file. Name wizard/config API helpers `wizard.js` etc., and after committing verify with `git ls-files --error-unmatch`.
- **Per-user UI flags** persist through the generic `PreferencesController`: `GET /api/preferences/{key}` + `PUT /api/preferences/{key}` (PUT, not POST → POST 405s). Used for the first-run `wizardcompleted` gate.
- **Frontend rebuild loop:** edit `src/` → `npm run build` (webpack, ~45-55s) → bump `appinfo/info.xml <version>` → `occ upgrade` (busts the immutable `/custom_apps/*.js` cache + resets php-fpm opcache). `js/` is **gitignored** (built by the packaging pipeline; commit only `src/`).
