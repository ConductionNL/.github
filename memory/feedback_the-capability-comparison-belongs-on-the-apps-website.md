---
name: the-capability-comparison-belongs-on-the-apps-website
description: "Ruben, 2026-10-07: a 'How <app> compares' comparison must not be in the app itself but on the app's own website (e.g. dossiq.conduction.nl/compare), for every app"
metadata:
  type: feedback
  node_type: memory
  hub: working-style
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

Ruben, pointing at the "How dossiq compares" tab on the in-app Features & roadmap page: "How dossiq compares should not be in the app but in the dossiq.conduction.nl page and that should be true for all our apps".

Done 2026-10-07 in dossiq#3312 and pipelinq#2195 (the only two apps that passed comparison data; all 20 core apps checked on development):
- the tab left FeaturesRoadmapView; the in-app page keeps one link "How dossiq compares to other case systems" (new tab, Dutch readers to /nl/compare);
- each Docusaurus docs site got `docs/src/pages/compare.js` serving `/compare` and `/nl/compare`, importing `openspec/parity/capabilities.json` straight from the repo so app data and site cannot drift;
- nextcloud-vue's own comparison view stays (removing it is a major version, which needs Ruben's permission); it is only to be marked not recommended.

**Why:** a market comparison is marketing for buyers, not a tool for the people working in the app.

**How to apply:** any new comparison, competitor table or "why us" content goes on the app's conduction.nl docs site, never into an app page or manifest.

Related: [[a-route-removed-from-a-menu-must-stay-reachable-elsewhere]]
