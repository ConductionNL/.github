---
name: nextcloud-base-tenant-install-and-config-traps
description: "How ConductionNL/Nextcloud-base installs apps and configures a tenant, and the traps found in Oct 2026: the nginx text in common.yaml is never deployed, per-host HSTS annotations do nothing, create-tenant-secret.sh regenerates every password, mail is off fleet-wide"
metadata:
  type: reference
  node_type: memory
  hub: ops-incidents
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Measured 13 to 16 Oct 2026 while building the Zuiddrecht tenant (clones under `~/zuiddrecht-demo/`).

- **App install:** a bash hook in `nextcloud-platform/values/common.yaml` (`nextcloud.hooks.before-starting` and `post-installation`, image `nextcloud:32.0.13-fpm`, no custom image). Before #140 only openregister, opencatalogi and openconnector could be pinned; every other app came from the app store, latest stable only, errors swallowed by `|| true`. #140 (merged 14 Oct) adds generic pins `tenant.apps.versions` (app id = repo name, unstable allowed, `.sha256` and info.xml id checked, failure logs ERROR and leaves the old app). Old `openconnector` pins (0.2.16 to 0.2.24) still work; builds from about 0.2.25-unstable are id `integriq` and are pinned under that key.
- **nginx:** chart nextcloud 8.9.0 treats `nginx.config.default` as an on/off switch and renders its own `files/nginx.config.tpl`. The nginx text in `common.yaml` only feeds the config hash and is never deployed. Serves `.mjs` correctly (checked on canary.commonground.nu). A local rehearsal must use the chart's config, not that dead text.
- **HSTS:** ingress-nginx reads HSTS only from its central ConfigMap; a per-Ingress `hsts-include-subdomains` annotation has no effect.
- **Secrets:** never re-run `create-tenant-secret.sh` on a live tenant, it regenerates every password; add keys with the `kubectl patch` recipe in `docs/SECRETS.md`.
- **Mail:** `common.yaml` switches `smtp.config.php` off for the whole fleet and no tenant had mail before draft #146 (`tenant.mail` block).
- **Startup probe:** default 15 min; a fresh 16-app install took 13 to 24 min, so the Zuiddrecht tenant sets 30 min.
- **Postgres:** in-cluster default `max_locks_per_transaction` 64 (draft #158 raises it to 1024).
- **Validators:** the `yamllint` in `~/.local/bin` is broken (ModuleNotFoundError) and makes all 89 tenants fail; use the `uvx` wrappers in `~/zuiddrecht-demo/p1/work/bin`.
- **Keycloak (cluster-infra KeyCloak repo):** the operator's OperatorGroup watches only namespace `keycloak` and 26.7.2 cannot watch a chosen list, so a per-tenant Keycloak CR is never reconciled; a per-tenant Keycloak would have to run without the operator.

Related: [[nextcloud-base-prs-need-robert-and-a-manual-argo-sync]] [[zuiddrecht-demo-environment]] [[or-magic-table-union-max-locks]]
