---
name: nc-vue-setup-wizard-manifest-contract
description: "nc-vue setup wizard contract (2.65 to 2.71): choice step `loadAction` loads per card, `requires` makes an optional step not-applicable when its app is missing, `setup.dismissAction` records a close on the server, and /api/setup/status must report exactly the manifest's step ids"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Built during the October 2026 pipelinq review and rolled out to 16 apps:
- **`loadAction` on a choice step** (nc-vue 2.65): each dataset card gets its own Load button and spinner. The server action reads `{dataset}` from the body, refuses an unknown one with 400, and stores the pick only after a successful load. Replaces the old `demo-data` choice plus `load-demo-data` run-action pair.
- **Dependency gate:** a missing required app swaps every step for one "Required apps are missing" step with Next disabled.
- **`requires` on a step** (2.65.x, #1349): if a required app is absent the step is "not applicable", neither met nor unmet, so an optional step no longer reopens the wizard on every page load.
- **`setup.dismissAction: "dismiss-setup"`** (2.71): Cancel posts the action; the app stores `setup_dismissed_version` and `/api/setup/status` returns `dismissed`, so a closed wizard stays closed in a fresh browser. Before this the close lived only in localStorage.
- **Status contract:** `/api/setup/status` must report exactly the manifest's step ids; each app has a unit test reading them from the manifest.
- **`config-fields` steps** show their `body` intro only since 2.71.
- Apps vendor `tests/schemas/app-manifest-v2.schema.json`; after a library bump re-copy it from the package or `validateManifestLag.spec.js` and check:manifest reject the new keys. Hydra gates 22/53 use the .github copy instead.

Related: [[setup-wizard-modal-blocks-every-e2e-test]] [[hydra-gates-validate-manifests-against-their-own-schema-copy]] [[setup-wizard-and-form-rules-from-the-pipelinq-review]]
