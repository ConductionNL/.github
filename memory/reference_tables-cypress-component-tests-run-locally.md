---
name: tables-cypress-component-tests-run-locally
description: "nextcloud/tables Cypress component tests DO run on this laptop since 17 Dec 2026: the binary was missing (~/.cache/Cypress/15.21.1), `npx cypress install` fixed it; run with env -u ELECTRON_RUN_AS_NODE --browser electron"
metadata:
  type: reference
  hub: hub_build-deps-e2e
  visibility: public
---

Until 17 Dec 2026 replies on nextcloud/tables said "Cypress component tests added, but I could not run Cypress locally". The only cause was a missing binary: `No version of Cypress is installed in ~/.cache/Cypress/15.21.1`. `npx cypress install` (in a Tables checkout with node_modules) fixed it.

Run: `env -u ELECTRON_RUN_AS_NODE npx cypress run --component --browser electron --spec cypress/component/<X>.cy.js`. A failing run leaves untracked `cypress/screenshots/`; delete it before committing.

Also learned the same day: a browser check of a Tables frontend change on instance V needs the browser cache cleared (the JS URL keeps `?v=<app version>`, so the old bundle stays cached): CDP `Network.clearBrowserCache` then reload. Browser checks found a bug the API checks missed (#3138 Import button enabled while the preview refused the menu); see [[live-api-and-frontend-test-every-change]].
