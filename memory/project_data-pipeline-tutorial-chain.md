---
name: data-pipeline-tutorial-chain
description: "Academy data-pipeline tutorial chain (OpenRegister→OpenConnector→OpenCatalogi) + Woo capstone — slugs, shared register, build gotchas"
metadata:
  node_type: memory
  type: project
  originSessionId: 7c926eda-a355-4fff-9a24-828cdfac8ee1
  hub: hub_programmes
  visibility: public
---

Built 2026-06-28 in `conduction-website/academy/`: three deep, OpenBuild-standard standalone tutorials forming a Pet Store data pipeline, plus a rewritten Woo capstone tying them together (source→register→catalog→DCAT feed).

Slugs / dirs:
- `model-data-with-openregister` (2026-06-28-…, 15 imgs) — registers/schemas/relations/objects/files/search/versioning/RBAC/config-import.
- `pull-data-with-openconnector` (2026-06-28-…, 12 imgs) — source/mapping/sync/run/schedule.
- `publish-catalog-with-opencatalogi` (2026-06-28-…, 7 imgs) — catalog scope + publish rule + DCAT feed.
- `woo-connect-external-api` (2026-06-15-… dir, KEEP slug) — rewritten as the 1-part Woo/DCAT **overlay capstone** referring to the three; 3 OC images live at the dir root (not in images/).

Standalone (no `series`), UI-first with `<Tabs groupId="dp-how">` UI/API/PHP; capstone keeps `series: woo-tutorial` partNumber 4. Format/template = the OpenBuild gold standard `2026-06-27-build-a-nextcloud-app-with-openbuild`. See [[petstore-demo-and-openbuild-tutorial]].

Shared live register the chain targets (NOT the OpenBuild `petstore`/212): **`petstore-academy` register id 2414**, schemas pet=4318, owner=4319, category=4320, tag=4321. Catalogi step added a `publicatiedatum` string prop to pet-academy + RBAC public-read gated on `publicatiedatum ≤ $now`; ~10 tidy pets, Spike future-dated (hidden).

Gotchas learned:
- **MDX break**: an unescaped `|` inside a backticked Twig expr in a markdown table (`` `{{ "now"|date(...) }}` ``) breaks the code span → "expected closing brace" compile fail. Escape as `\|`. Keep all `{{ }}`/JSON in code fences or backticks; in JSX children wrap literal braces as `{'{ ... }'}`.
- The Docusaurus dev console "tag `<admonition>` is unrecognized" ERROR is a **benign global quirk** — present even on the untouched OpenBuild page. Not a regression.
- Swagger Petstore **v3** (`petstore3.swagger.io`) was 500; **v2** (`petstore.swagger.io/v2/pet/findByStatus?status=available`) works and is the source used.
- OpenCatalogi **0.7.41**: Catalogs management UI + in-app Search broken (deployed bundle predates the `resolveManifestSentinelsSync` fix in dev `src/main.js`); dashboard works. Per-catalog `/api/catalogs/<slug>/dcat` + dataset nodes gated behind a `hasDcat` catalog flag the shipped catalog schema (54) doesn't expose → documented honestly. `/api/publications` and `/api/dcat` work anonymously.
- Verify academy MDX by loading `localhost:3200/academy/<slug>` in a browser (dev server is client-rendered, so `curl` won't show titles); check console for "Module build failed".
