---
name: an-endpoint-source-page-must-set-its-own-sourceconfig
description: "CnPageRenderer fills sourceConfig with the whole page config when none is set, so a page using entitySource 'endpoint' has to declare sourceConfig itself."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

- nextcloud-vue #1750 adds `entitySource: "endpoint"` with `sourceConfig: { url, rowsPath?, ...params }`: the url goes through generateUrl and is fetched with the session, so the endpoint authorises itself (dossiq's role-guarded `/api/intake/triage`, `rowsPath: results`). Other keys, quick-filter filters and sidebar choices are sent as query parameters.
- Trap: without an explicit sourceConfig the renderer passes the entire page config, so every page key is sent as a parameter and `url` is missing.
- Why an endpoint source: the generic object endpoint would expose original mail that the triage route role-guards.
**How to apply:** always write sourceConfig on endpoint pages; a manifest key `collectionUrl` does not exist, only the CnIndexPage prop.
