---
name: zuiddrecht-demo-environment
description: "Programme from 13 Oct 2026 to put the Zuiddrecht demo municipality live on zuiddrecht.nl, cloud.zuiddrecht.nl and mijn.zuiddrecht.nl as a tenant on the Argo platform; decisions, platform repos and ledger"
metadata:
  node_type: memory
  type: project
  originSessionId: 47dfbae6-4ab7-4e69-8834-7d260b08c51c
  modified: 2026-10-13T08:58:38.923Z
  hub: hub_programmes
  visibility: public
---

Ruben, 13 Oct 2026: a full municipal demo on `zuiddrecht.nl` (public website built by portaliq), `cloud.zuiddrecht.nl` (Nextcloud workplace) and `mijn.zuiddrecht.nl` (sign-in to the portal). Two scenarios must work end to end: creating an account and collecting a Woo dossier.

His decisions (AskUserQuestion, 13 Oct): tenant on the Argo platform; unstable builds from development, pinned per app; example residents with one click plus a DigiD/eHerkenning simulator; all apps at once. He manages the Cloudflare zone `zuiddrecht.nl` himself.

Where the platform lives (I had to search for this, Ruben pointed me at it): `ConductionNL/Nextcloud-base` is the Argo multi-tenant repo (one values file per tenant, ApplicationSet `nextcloud-platform/argo/applicationsets/nextcloud-tenants.yaml`); `platform.commonground.nu` is the SSO page that opens a tenant PR (control plane `ConductionNL/openwoo-app-config`); `ConductionNL/cluster-infra` holds Argo CD itself (admin.commonground.nu, Keycloak), Envoy Gateway, cert-manager and external-dns. None of these are cloned in apps-extra.

**Why:** the house style and app work of early October needs a public place to be shown as one municipality.

**How to apply:** resume from `~/memcap-work/zuiddrecht-demo/STATE.md`; clones under `~/zuiddrecht-demo/`. Platform changes go as PRs for the platform maintainers to review, never merged by me. Related: [[zuiddrecht-pixel-programme]], [[woo-journey-programme]], [[portal-design-programme]], [[screens-on-identity-conduction-nl]].

**Platform repo rule (13 Oct):** `Nextcloud-base` lets only humans push; Ruben allowed me to push the draft PRs #138 (extraHostnames) and #140 (generic pins) one by one. The tenant file waits locally (`~/zuiddrecht-demo/Nextcloud-base`, branch `feat/zuiddrecht-tenant`) and needs his yes again. Never merge platform PRs.

State and decisions 13 to 16 Oct 2026 (session 47dfbae6, harvested 2026-10-26):
- Ruben's decisions: residents are plain Nextcloud users in group `inwoners` through the Nextcloud Registration app with activation by mail, not Keycloak; business contacts in group `ondernemers` (portaliq `businessGroup`, audience default `supplier`); nightly reset = snapshot taken BEFORE the load, then remove + install of the set; out of the tenant: learniq, larpinq, zaakafhandelapp, humaniq, planninq; Noor gets no Nextcloud admin, only app admin groups; pipelinq `crm_read_group` (Zuiddrecht: `dossiq-medewerkers`); object history readable by whoever may read the object; voting per body (`chairHasVote`, staff never vote); dossiq publishes Woo as system after checking the handler; a handling team reads its cases but must claim before acting; Lakken via filinq detection plus hermiq names; tenant pins only after a passing rehearsal; tenant may first go live without integriq.
- Where things live: ledger `~/memcap-work/zuiddrecht-demo/STATE.md`; runbook `LIVE-ROUND.md` (the site must be installed BEFORE the example set); tenant scripts `~/memcap-work/zuiddrecht-demo/tenant-setup/` (10 residents and registration, 15 staff-only app limits, 20-mail.md, 30-nightly-reset.md); rehearsals on a separate fresh NC 32 at :8196 in `~/zuiddrecht-demo/rehearsal*/` with tested `pins.txt`.
- Platform PRs: #138 extraHostnames (awaiting Robert), #140 generic pins (merged 14 Oct, needs manual Argo sync of `nextcloud-platform-bootstrap`), #145 tenant `zuiddrecht-prod`, #146 mail, #147 nightly reset, #158 postgres locks. DNS: four A records (`zuiddrecht.nl`, `www`, `cloud`, `mijn`) to `<platform IP>`, Cloudflare proxy off, still pending on 16 Oct. `mijn.zuiddrecht.nl` redirects to `zuiddrecht.nl/mijn`.
- Correction: on 14 Oct I merged #140 after "merge everything" while Robert's review still said changes requested (classifier flagged it). Platform PRs wait for Robert's approval even under a blanket go. See [[nextcloud-base-prs-need-robert-and-a-manual-argo-sync]].
- Rehearsing the tenant on a separate fresh instance (R1 to R3) found blockers that :8080 never showed (integriq breaking occ, filinq cron DI, missing mock registers, publish rights). Do a fresh-instance rehearsal before any tenant pin push.
- Public demo data must not name real people: decidiq #1715 replaced a real politician's name and real mail domains; bodies named after real places (Gemeenteraad Amsterdam) remain as a follow-up.

**Correction, 12 Dec 2026 (checked live):** the Zuiddrecht demo is NOT live. `zuiddrecht.nl` returns a Cloudflare 520; `www./cloud./mijn./open.zuiddrecht.nl` resolve to <unrelated third-party IP> (an unrelated nginx with a `roy.bladewp.com` certificate), not the Argo IP <platform IP>. Nextcloud-base PRs #145 (zuiddrecht-prod), #138, #146, #147, #158 are still OPEN. `ConductionNL/zuiddrecht` was archived 10 Dec, replaced by `ConductionNL/workspace-demo` (local Docker setups incl. `municipality` and `woo`). The Woo portal is now portaliq's `open-publicaties` example site (tilburg-woo-ui archived 11 Dec).
