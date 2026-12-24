---
name: a-later-bundle-build-deletes-an-earlier-ones-chunks
description: "Running npm run build:admin AFTER build:site deletes the site bundle's async chunks — the entry file survives, so the failure is a 404 on a lazy import, not a missing bundle"
metadata:
  node_type: memory
  type: reference
  hub: dev-environment
  visibility: public
---

Portaliq ships three webpack entries (`build:admin`, `build:portal`, `build:site`) into ONE output dir, `js/`. The admin config cleans that dir; `webpack.site.js` deliberately does not, and its header comment says so. `npm run build` orders them so the site goes LAST.

**Build them out of order and the site's async chunks vanish.** Measured 2026-08-27: after a `build:site` (which emitted `593.js`, `629.js`, `367.js`) followed by a `build:admin`, `js/` held every `portaliq-*.js` file — including `portaliq-site.js` at its correct size — and none of the numbered chunks. `ls js/ | grep -v portaliq-` printed nothing.

**The failure mode is not "the site is broken".** The entry bundle loads, the page renders, and only the lazily-imported pieces are missing — the publication-detail block, the federated search, and (this session) the floating editing control, whose `defineAsyncComponent` import 404s. I spent a diagnosis cycle on the runtime config and the probe URL before checking whether the chunk existed on disk.

🔑 After ANY partial rebuild, check `ls js/` for the numbered chunks, not just for the entry file. `npm run build` is the only safe rebuild when more than one entry is in play.

Related: [[hub_build-deps-e2e]].
