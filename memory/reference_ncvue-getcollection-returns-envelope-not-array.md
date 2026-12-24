---
name: ncvue-getcollection-returns-envelope-not-array
description: "objectStore.getCollection() returns the paginated ENVELOPE {results,...}; mapping it as an array throws and silently blanks the UI"
metadata:
  node_type: memory
  type: reference
  originSessionId: ab58fbf8-f5c5-4558-b5a1-288fb89e3b64
  modified: 2026-07-24T16:13:18.076Z
  hub: hub_platform
  visibility: public
---

🔥 **`objectStore.getCollection(type)` returns the paginated ENVELOPE
(`{ results, total, page, ... }`), never a bare array.**

```js
// WRONG — throws "(intermediate value).map is not a function", blanks the view
const rows = objectStore.getCollection('module')
return (rows || []).map(...)

// RIGHT — the shape LicensePostureView / OrganisatieIndex / Dashboard already use
const collection = objectStore.getCollection('module')
return (collection?.results || []).map(...)
```

`(x || []).map` does **not** protect you: the envelope is truthy, so `|| []` never
fires and `.map` blows up inside a computed. Vue swallows it into a console
TypeError and renders **nothing** — the step/list just looks empty.

Live-caught twice on softwarecatalog:
- suite-wizard step 2 was completely blank ⇒ **no application could ever be
  attached to a suite** (sc#405, 2026-07-24)
- portfolio-report org picker was dead — different root cause (schema resolved via
  an unpopulated `voorzieningen_config.<x>_schema` key instead of the **schema
  slug**) but the same "silently empty picker" symptom (sc#392)

## 🔑 Rules
- Register store object types by **schema SLUG** against
  `voorzieningenConfig.register` — the path `useSelfFetchList.js` uses. Several
  `voorzieningen_config.<x>_schema` keys are **never populated**.
- Put the mapping in a **pure util** and unit-test it against BOTH shapes
  (envelope + bare array + null-while-loading). A computed inside a `.vue` is the
  blind spot — specs that only cover `src/utils/*.js` will pass while the screen
  is empty.
- Detector: `grep -rn "getCollection(" src/ | grep -v '\.results'`

Same family as [[or-objectservice-findall-signature-and-fake-drift]]
(return-shape drift) — an empty screen with one console TypeError is the tell.
