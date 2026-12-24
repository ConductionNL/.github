---
name: an-ncvue-import-missing-from-the-entry-renders-nothing
description: "Importing a component from @conduction/nextcloud-vue that exists in its source but is not exported from the package entry gives undefined; Vue renders an empty page with no error and webpack only warns 'export was not found' while exiting 0"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: ca5e2c1c-6848-4df9-bfac-623f5ead0d87.md
  visibility: public
---

2026-10-05, pipelinq#2149: the new "Modules en meer" page was blank after 25 seconds with no console error, while the Reports page next to it worked. `ModulesPage.vue` imported `CnReportsPage` from `@conduction/nextcloud-vue`; in 2.60.0 that component lived in the library source (the page renderer used it for type "reports") but was not in the package entry, so the import was undefined. webpack printed "export 'CnReportsPage' was not found" in the build log and exited 0; nobody read the warnings. The lane's tests only checked that the page was declared, not that it rendered.

Guards added there: a vitest that reads the library entry (`dist/esm/index.js`) and fails on any import in `src/` the library does not export (control: a name that cannot exist), and a test that mounts the real page with the real config and router and counts the rendered links. 2.61.0 later exported CnReportsPage.

**How to apply:** after any build, `grep -c "was not found" <build log>` must be 0; when a library page renders nothing, check whether the imported name is in the package's entry before debugging the app.

Related: [[stale-node-modules-green-build-broken-app]] [[a-new-manifest-page-type-must-land-in-three-places]]
