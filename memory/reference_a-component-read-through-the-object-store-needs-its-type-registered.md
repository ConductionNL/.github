---
name: a-component-read-through-the-object-store-needs-its-type-registered
description: pipelinq's DeliverabilitySettings asked the object store for mailTransport and no HTTP request was ever issued, because the slug was missing from src/config/objectTypes.js
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

A pipelinq component that calls `objectStore.fetchCollection('<slug>')` gets **silence, not an error**, when `<slug>` is absent from `src/config/objectTypes.js`. No request leaves the browser, no console error appears, and the component renders its own empty state — which reads exactly like "there is no data".

**Measured 2026-09-05.** `DeliverabilitySettings.vue` showed *"No mail transports configured yet"* on every tenant while `GET /api/objects/pipelinq/mailTransport` returned **three** rows including the seeded `Instance mail server` (default, active). The admin page issued collection reads for `pipeline`, `skill`, `agentProfile`, `productCategory`, `channelProvider`, `messageTemplate`, `messageSendBudget` and `posRole` in the same page load, and **none for `mailTransport`**. Fixed in pipelinq#1803 by adding the slug.

🔑 **The tell:** record the network on the page and look for the collection request. An absent request means the type is unregistered; a `200` with `results: []` means the data really is missing. The panel could not tell you which, and neither can a screenshot.

🔑 **The sweep that proves it is one gap and not a pattern:**
```bash
grep -rn "fetchCollection('" src/ --include=*.vue --include=*.js \
  | sed "s/.*fetchCollection('\([a-zA-Z]*\)'.*/\1/" | sort -u \
  | while read t; do [ "$(grep -c "slug: '$t'" src/config/objectTypes.js)" = 0 ] && echo "MISSING: $t"; done
```

⚠️ **This does NOT apply to declarative manifest pages.** A `type:index`/`type:detail` page takes its register and schema from the manifest `config`, so `article`, `mailingList`, `subscription`, `socialPost`, `keywordTarget` and `competitor` all render correctly while being absent from `objectTypes.js`. Only a component that reaches for the store itself needs the registration — which is why this hid behind six working pages.
