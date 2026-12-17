---
name: an-app-store-outage-reads-as-an-invalid-tar-gz
description: "On 2026-10-11 apps.nextcloud.com rejected a valid pipelinq package three times as \"not a valid tar.gz archive\" because the store had published nothing from anyone for ~15 h; check store-wide activity before debugging the package"
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

pipelinq 0.5.20-beta (2026-10-11): the release workflow's store upload got HTTP 400 "pipelinq-...tar.gz is not a valid tar.gz archive". The GitHub tarball was fine (tar and Python tarfile open it, it differed from the accepted 0.5.19 by one JS chunk). The newest release from ANY app in the store was from 15:43 UTC that day; nothing was published until 06:46 UTC the next morning, after which a plain re-run of the failed job was accepted. Each retry leaves an unused beta tag on GitHub (harmless).

Related store behaviours seen the same fortnight:
- "Release uploaded to App Store successfully" in the log is not publication: on 2026-10-10 three accepted uploads appeared in the catalogue only ~40 min later, and the store has accepted uploads before without ever publishing them. Check the store's own listing.
- The instance then caches the catalogue (see the linked memory), so `apps/update` is refused within a second until the cache refreshes; that refusal changes nothing on the instance.

**How to apply:** on a store rejection, first check whether anyone's release was published recently; if the store is quiet, wait and re-run the failed job once it moves instead of changing the package.

Related: [[nc-instance-caches-the-app-store-catalogue-for-an-hour]] [[updating-apps-on-cloud-conduction-nl]] [[openregister-and-opencatalogi-store-certificates-revoked]]
