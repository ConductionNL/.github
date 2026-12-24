# Pinia Store Bootstrap — `useObjectStore`

The canonical store. Use it for every OpenRegister CRUD path per ADR-022. Do NOT hand-roll a per-schema `defineStore('meeting', ...)` — that pattern is dead code and accumulates fast (decidesk shipped 840 lines of per-schema stores in 2026-04, 770 of which were never imported).

## main.js + pinia.js

```javascript
// main.js
import Vue from 'vue'
import { PiniaVuePlugin } from 'pinia'
import pinia from './pinia.js'
import { initializeStores } from './store/store.js'

Vue.use(PiniaVuePlugin)

initializeStores().then(() => {
    new Vue({ pinia, router, render: h => h(App) }).$mount('#content')
})
```

```javascript
// pinia.js — setActivePinia is required because initializeStores() runs
// before app.$mount(). Without it, useStore() returns a detached store
// missing its plugin chain and registerObjectType() silently no-ops.
import { createPinia, setActivePinia } from 'pinia'
const pinia = createPinia()
setActivePinia(pinia)
export default pinia
```

## store/store.js

```javascript
import { generateUrl } from '@nextcloud/router'
import { useObjectStore } from '@conduction/nextcloud-vue'
import { useSettingsStore } from './modules/settings.js'

export async function initializeStores() {
    const settingsStore = useSettingsStore()
    const objectStore = useObjectStore()

    objectStore.configure({
        baseUrl: generateUrl('/apps/openregister/api/objects'),
    })

    await settingsStore.fetchSettings()
    const register = settingsStore.getSettings.register || '<your-app-slug>'

    // Register every object type any view references. Missing a type
    // here makes `useListView('that-type', { objectStore })` throw
    // "Object type X is not registered in the store".
    objectStore.registerObjectType('meeting',     'meeting',     register)
    objectStore.registerObjectType('agenda-item', 'agenda-item', register)
    // ...one line per schema...

    return { settingsStore, objectStore }
}

export { useObjectStore, useSettingsStore }
```

## Using the store from views

```javascript
// MyResourceList.vue — index page
import { useObjectStore, useListView, CnIndexPage } from '@conduction/nextcloud-vue'

export default {
    setup() {
        const objectStore = useObjectStore()
        const listView = useListView('meeting', { objectStore })
        return { ...listView, objectStore }
    },
    // template binds <CnIndexPage :objects="objects" :loading="loading" ... />
}
```

```javascript
// MyResourceDetail.vue — detail page
import { useObjectStore, useDetailView } from '@conduction/nextcloud-vue'

export default {
    setup(props) {
        const objectStore = useObjectStore()
        const detailView = useDetailView('meeting', props.id, {
            objectStore,
            listRouteName: 'Meetings',
            detailRouteName: 'MeetingDetail',
        })
        return { ...detailView, objectStore }
    },
}
```

## Tier 4 — manifest-driven app shell

For new apps, prefer the manifest-driven shell shipped by `@conduction/nextcloud-vue` instead of hand-writing `App.vue` + a `MainMenu.vue` + a router config. Declare routes, navigation, and dependencies in `src/manifest.json` (validated against [`schemas/app-manifest.schema.json`](https://codeberg.org/Conduction/nextcloud-vue/raw/branch/development/src/schemas/app-manifest.schema.json)) and let the library render the shell:

```vue
<!-- App.vue -->
<template>
    <CnAppRoot
        :manifest="manifest"
        app-id="<your-app-slug>"
        :is-loading="isLoading"
        :custom-components="customComponents"
        :translate="translate" />
</template>

<script>
import { CnAppRoot, useAppManifest } from '@conduction/nextcloud-vue'
import { translate } from '@nextcloud/l10n'
import bundledManifest from './manifest.json'
import customComponents from './customComponents.js'

export default {
    setup() {
        const { manifest, isLoading } = useAppManifest('<your-app-slug>', bundledManifest)
        return {
            manifest, isLoading, customComponents,
            translate: (key) => translate('<your-app-slug>', key),
        }
    },
}
</script>
```

```javascript
// router/index.js — generated from the manifest, no hand-written routes.
import { CnPageRenderer } from '@conduction/nextcloud-vue'
import manifest from '../manifest.json'

const routes = manifest.pages.map((page) => ({
    name: page.id,
    path: page.route,
    component: CnPageRenderer,
    props: page.route.includes(':'),
}))
routes.push({ path: '*', redirect: '/' })

export default new Router({ mode: 'history', base: generateUrl('/apps/<slug>'), routes })
```

The manifest's `menu[]` entries support a `section` field (`"main"` | `"settings"`) — `section: "settings"` items render in `NcAppNavigation`'s `#footer` slot, anchored to the bottom of the navigation. External links use `href` instead of `route`. See [decidesk/src/manifest.json](https://codeberg.org/Conduction/decidesk/src/branch/development/src/manifest.json) and the [migration guide](https://codeberg.org/Conduction/nextcloud-vue/src/branch/development/docs/migrating-to-manifest.md) for a full Tier 4 example.

Adoption is incremental — the four tiers (just `useAppManifest` → `+ CnPageRenderer` → `+ CnAppNav` → `+ CnAppRoot`) all work; pick the tier that matches what the app needs.

## Rules summary

- ONE `useObjectStore` instance for the whole app. Do not `defineStore('meeting', ...)` / `defineStore('decision', ...)` / etc.
- Every type referenced by a view (`useListView('X')`, `useDetailView('X')`, `objectStore.fetchCollection('X')`, etc.) must be registered in `initializeStores()`. Forgetting one is a runtime error, not a missing-feature.
- Genuine domain actions that the canonical store can't express — lifecycle transitions, LLM workflows, multi-step approval flows — are fine as **separate** small stores or composables. Just don't duplicate CRUD.
- `setActivePinia(pinia)` in `pinia.js` if `initializeStores()` runs before mount.
- App-specific reads of an external endpoint (e.g. `/apps/<your-app>/api/settings`) belong in their own small store, like `settings.js`.
