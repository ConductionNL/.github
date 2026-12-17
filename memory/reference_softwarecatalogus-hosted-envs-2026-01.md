---
name: softwarecatalogus-hosted-envs-2026-01
description: "Hosted softwarecatalogus envs as of January 2026: separate frontend and Nextcloud backend hosts, credentials in CLAUDE.local.md, no database access so fixes go through the API"
metadata:
  type: reference
  node_type: memory
  hub: ops-incidents
  harvested_from: prompts-2026-01.md
  visibility: public
---

State on 2026-01-23 to 2026-01-28 (may have moved since; check before relying on it):

- **Frontend and backend are different hosts** (Ruben, 2026-01-23). Frontend
  `softwarecatalogus.accept.opencatalogi.nl` proxies `/api/...` to the Nextcloud backend
  `softwarecatalogus.performance.commonground.nu` ("performance", which Ruben called acc, not production).
- From 2026-01-26 a second env: backend `softwarecatalogus.performance.accept.commonground.nu`,
  frontend `performance.accept.opencatalogi.nl`.
- Locally then: frontend on :3000 (nginx pass-through), Nextcloud on :8080, not :80 (2026-01-26).
- Credentials for the hosted envs live in `CLAUDE.local.md`; Ruben pointed there on 2026-01-28. Never copy them into memory or code.
- **No database access** on the hosted envs: fix data through the OpenRegister API (schema API, `objects/validate`, the bulk validation endpoints per register/schema) (2026-01-19).
- Solr is off there; facets run straight from the database (2026-01-22).
- Hosted Nextcloud was 30 while local was 32, so code using newer server APIs (e.g. `QueryBuilder::escapeLikeParameter()`) broke only there (2026-01-21).
- Hosted PostgreSQL lacked `pg_trgm`, so `similarity()` failed only there (2026-01-26).
- Updates arrive through the app store (beta channel); see [[nc-instance-caches-the-app-store-catalogue-for-an-hour]].

**How to apply:** when something works locally and fails online "with the same code", compare schemas, server version and database extensions before the code.

Related: [[schema-changes-go-to-db-config-file-and-every-env]], [[bruteforce-disable-flag-is-not-a-kill-switch]]
