---
name: nextcloud-base-tenant-provisioning-facts
description: "How a tenant is created on the Argo platform (measured 14 Dec 2026): tenant file, ApplicationSet, ESO admin password, platform.commonground.nu portal as PR writer, NO required review on tenant PRs, repo is PUBLIC"
metadata:
  node_type: memory
  type: reference
  hub: ops-incidents
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-14T10:28:42.150Z
  visibility: public
---

Measured read-only on 14 Dec 2026 (research for "manage customer environments from stackiq").

- **Tenant file:** `nextcloud-platform/values/tenants/tenant-<org>-<env>.yaml` in ConductionNL/Nextcloud-base (template `values/templates/tenant-template-postgres.yaml`). Host derives from the name (prod `<org>.commonground.nu`). No size/mail/reset keys on main (mail = #146, reset = #147, extra hosts = #138/#142).
- **Argo:** ApplicationSet `nextcloud-tenants` (git file generator on `release`), one Application `nc-<name>`, automated prune+selfHeal. `promote-tenant-changes.yaml` fast-forwards `release`/`release-accept` right after a tenant-only push: tenant edits reach prod with no canary. A new tenant file needs NO manual bootstrap sync; only ApplicationSet/AppProject changes do.
- **Merge windows** (`scheduled-merge.yaml`) apply to PLATFORM PRs (label `merge-wave/<n>`, Mon-Thu 17:00-07:00); tenant-only PRs can merge any time.
- **No required review:** the only ruleset on main has 3 required checks, no pull_request rule; Developers team and org admins bypass. CODEOWNERS covers only docs/. "The merge stays a human gate" is convention only.
- **First admin:** ESO `ExternalSecret` (`charts/tenant-secret`) makes `nextcloud-secrets` with user `admin` and a 32-char generated password (`refreshInterval: "0"`, Retain). Never re-run `create-tenant-secret.sh` on a live tenant ([[nextcloud-base-tenant-install-and-config-traps]]).
- **PR writer that already exists:** platform.commonground.nu = repo ConductionNL/openwoo-app-config `webgui/` (gitlib.py opens `add-tenant/<name>` PRs with a maintainer PAT, argo-status, one-time `/reveal/<token>` admin password for staff via burnstore). Only offers opencatalogi/openconnector/openregister.
- **Both Nextcloud-base and openwoo-app-config are PUBLIC**; `scripts/env.example` holds realistic-looking passwords (to verify/rotate).
- **Canon conflict:** keepiq REQ-PHO-002 and ADR-008 say the environment admin account is never handed over; Ruben's 12 Dec decision: clients create their own admin. Handing first-user credentials via keepiq needs an explicit decision.

Related: [[nextcloud-base-prs-need-robert-and-a-manual-argo-sync]], [[environments-programme]].
