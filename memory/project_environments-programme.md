---
name: environments-programme
description: "12 Dec 2026 programme: cloud.conduction.nl (AIO, stays) with new dashboard + mijn.conduction.nl/mijn.commonground.nu portals on ONE instance, static commonground.nu, dawo/vng/proxy/officeeu.commonground.nu demos, Zuiddrecht on Argo, credentials via keepiq; ledger ~/memcap-work/environments/STATE.md"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Resume from the ledger `~/memcap-work/environments/STATE.md` (goal, Ruben's decisions of 12 Dec, waves, open items).

**Decisions (Ruben, 12 Dec 2026):** cloud.conduction.nl STAYS on Nextcloud AIO (only Ruben runs occ upgrade; ask before deploying). mijn.conduction.nl and mijn.commonground.nu run on ONE instance (cloud.conduction.nl) as two portaliq portals with their own host and thematiq theme. Zuiddrecht goes on the Argo platform as a tenant (Nextcloud-base #138/#142/#145/#146/#147, Robert reviews, humans merge). Release gate: pixel-perfect vs boards ([[hosted-environments-release-pixel-perfect-and-officeeu-files]]).

**Why:** the 12 Dec investigation found none of it live: Zuiddrecht never shipped (PRs open since Oct), no demo tenants, no mijn.* hosts, a dangling commonground.nu GitHub Pages apex (deleted 12 Dec) and www.commonground.nu redirecting to dashkube.com.

**How to apply:** agents never push or merge Nextcloud-base and never touch the cluster; prepare PR text for Robert. commonground.nu surfaces never name an operator (a private note). Credential handover: keepiq one-time items shown in the portal to the logged-in client contact, never by mail; clients create their own admin account. Related: [[zuiddrecht-demo-environment]], [[updating-apps-on-cloud-conduction-nl]], [[nextcloud-base-prs-need-robert-and-a-manual-argo-sync]].

**Second decision batch (Ruben, 12 Dec 2026):** keepiq may release a client credential once via the server (ICrypto-wrapped, deleted on reveal) as a named exception to its ADR-003 "always end-to-end"; true E2E with a recipient device key is the planned upgrade. Client environment data is owned by stackiq installations (fed by integriq). mijn.conduction.nl and mijn.commonground.nu share Conduction's one client list in pipelinq. Staff "Naar mijn zaken" goes to pipelinq; a pipelinq Conduction example set is being built.
