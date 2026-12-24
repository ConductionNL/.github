---
name: released-packages-shipped-without-src-manifest-json
description: "Until .github#832 (2026-10-09) the shared release rsync dropped all of src/, including src/manifest.json, so on store installs OpenRegister's deep-link registry was empty and every notification link fell back to a dashboard; a git-checkout instance hides this"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Symptom on cloud.conduction.nl (2026-10-09): "Client changed" notifications linked to OpenRegister's hash route and opened a dashboard, while on the local :8099 instance (git checkouts) the same notification opened the client page.

Cause: apps declare their detail routes in `src/manifest.json` (`deepLinks`), and OpenRegister's `GenericDeepLinkRegistrationListener` reads that file from disk. The fleet release workflows (`release.yml`, `release-beta.yml`, `release-stable.yml` in ConductionNL/.github) rsync'd the package excluding `/src`, so released apps had no manifest; `GET /apps/openregister/api/manifest/<app>` answered 404 on cloud and 200 locally. Fix .github#832: keep `src/manifest.json`, still drop the rest of `src/`. Effective from each app's next release.

Two more conditions for a working link (OpenRegister #4521, pipelinq #2376):
- `occ background-job:worker` loads no apps, so OR's `boot()` never ran there and the registry was empty in background notification jobs (cron.php does load apps). The registry now asks the apps itself when read empty.
- The manifest `deepLinks` block needs an entry per schema that notifies; pipelinq had none for `crmTask`, so task notifications fell back to OR's object view.

**How to apply:** when something works on a git-checkout instance but not on a store install, diff what the release package actually contains (download the tarball) before suspecting data.

Related: [[updating-apps-on-cloud-conduction-nl]] [[manifest-schema-ref-must-be-slug]]
