---
name: a-portal-with-only-digid-sign-in-shows-an-empty-site
description: "A portaliq portal whose sign-in modes are DigiD only serves visitors an empty website; every portal declaration must list the public mode first"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Found live on the school portals, about 2026-10-05: the sites looked empty until the `public` mode was added. Proven mode sets: wilgenboom public+digid; vaartveld public+nextcloud+digid; esdoornveen and warmtepompacademie public+nextcloud+eherkenning.

**How to apply:** in `lib/Settings/portals/*.json` (or any portal declaration) list `public` first.
