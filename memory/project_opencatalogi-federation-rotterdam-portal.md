---
name: opencatalogi-federation-rotterdam-portal
description: "OpenCatalogi federation + Rotterdam portal programme — findings and the three PRs it produced (nldesign#363, portaliq#192, opencatalogi#928)"
metadata:
  node_type: memory
  type: project
  originSessionId: 99ca41fe-61e1-4d33-8949-fc5289b47e34
  modified: 2026-08-20T10:48:15.308Z
  hub: hub_programmes
  visibility: public
---

Status as of 2026-08-20: 3 PRs open — nldesign#363, portaliq#192, opencatalogi#928.

🔴🔥 **`directory.opencatalogi.nl` IS EMPTY** — `{"results":[],"total":0}` on
HTTP 200. A fresh install federates *successfully* and receives nothing, so the
resulting portal looks broken to whoever installed it. Demo rig is 2 local
instances: `docker-compose.demo.yml` + `docker/demo/provision.sh`, ports
8580/8581.

🔴🔥 **A PUBLICATION WITHOUT `publicationDate` IS INVISIBLE TO VISITORS AND
VISIBLE TO THE ADMIN WHO SEEDED IT** →
[[publications-need-publicationdate-to-be-anonymously-visible]].
`status: "published"` is NOT the gate — the date is.

🔴🔥 **COUNTING FACET BUCKETS CANNOT TELL YOU WHOSE ROWS THEY ARE — I got this
wrong twice** → [[counting-facet-buckets-hides-whose-rows-they-are]].
🔑 Compare the bucket SET against `_aggregate=false`.

🔴 **Portal content is scoped by portal SLUG, not id.** A page holding the UUID
renders the portal's chrome around a 404. **No domain fallback**: a portal
serves only a `verified: true` hostname.

🔴 **The SSRF guard blocks ALL private-address directories**, so
`docker-compose.federation.yml` never could sync. Added opt-in
`allow_internal_directories` — default off, private ranges only, metadata IP
still blocked.

⚠️ **Only 4 of 48 nldesign token sets defined the `--utrecht-*` / `--ams-*`
component vocabulary** — the other 44 render NLDS defaults with a single accent
colour. `scripts/generate-brand-set.mjs` composes a full set from upstream plus
the VNG role layer.

## Index detail moved out of MEMORY.md (2026-08-20)

- 🔴 **`directory.opencatalogi.nl` IS EMPTY** — a fresh install federates *successfully*
  and receives nothing.
- **A PUBLICATION WITHOUT `publicationDate` IS INVISIBLE TO VISITORS, VISIBLE TO THE
  ADMIN WHO SEEDED IT** → [[publications-need-publicationdate-to-be-anonymously-visible]].
- **COUNTING FACET BUCKETS CANNOT TELL YOU WHOSE ROWS THEY ARE** (got this wrong twice)
  → [[counting-facet-buckets-hides-whose-rows-they-are]].
