---
name: a-fresh-learniq-school-portal-install-needs-operator-steps
description: "A fresh learniq school-portal install (proof instance :8092, 2026-10-06) needs slow example-set loads, a mandatory occ maintenance:repair, an issuer set by occ config, and has no eHerkenning stub"
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

- Each `occ learniq:example-set:load <set>` took 238 to 897 s. Portal declarations are `lib/Settings/portals/<set>.json`; a second load writes nothing.
- `occ maintenance:repair` is mandatory afterwards (it still built 919 learner profiles, 668 readable copies, 638 attendance summaries).
- The provisioner sets no organisation on a portal, and there is no UI/API for an organisation's DigiD issuer: `occ config:app:set ... org_presentation_<uuid>`.
- The issuer needs `loaClaim`/`loaMap`, else sessions are trust `low` (see [[portaliq-dev-login-mints-low-trust-so-guardian-pages-vanish]]).
- Training participants have no portal account (`{"error":"no_portal_account"}`); no eHerkenning stub exists.
- `docker network create` failed with "all predefined address pools have been fully subnetted"; pass an explicit `--subnet`.

**How to apply:** follow `~/memcap-work/portal-proof/INSTALL.md` (every proven command); proof run 3 (9 Oct) installed cleanly from the docs.

Related: [[school-design-programme]]

- The portaliq provisioner never changes an existing portal. A new menu layout (for example learniq po.json `residentMenu.groups`, 5 Nov 2026) reaches a portal only when its example set is loaded fresh.
