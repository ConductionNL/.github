---
name: tables-project-management-lives-in-conduction-nextcloud
description: "Since 30 Nov 2026 the buildiq parity / Tables App Builder project plan and draft issues live in Conduction's Nextcloud (cloud.conduction.nl, Talk/Nextcloud Tables), read and written through the Windows sync folder; GitHub docs/project is frozen."
metadata:
  node_type: memory
  type: reference
  hub: hub_programmes
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-11-30T10:53:43.516Z
  visibility: public
---

Ruben decided on 30 Nov 2026 that project management for the Tables work (buildiq parity plan, draft issues,
sprint status) moves to Conduction's own Nextcloud: https://cloud.conduction.nl/apps/files/files/1592?dir=/Talk/Nextcloud%20Tables
(a Talk conversation folder the team shares).

Access from WSL: the Windows Nextcloud desktop client syncs it to
`/mnt/c/Users/ruben/Nextcloud/Talk/Nextcloud Tables`. Reading and writing there works; written files sync to the
cloud and are visible to the team.

Layout (30 Nov): `Plan/` (README + 01-14, the source of truth), `Issues-2/` and `Issues-Concise/` (Robert's
drafts, never overwrite), `Issues-3/` (our remaining drafts, one file per issue in Robert's format), `Frontend/`
(sprint status), `Archive/`. Where Robert and we drafted the same step, Robert's draft wins. The GitHub copy
(ConductionNL/tables `docs/project-plan-buildiq-parity`, docs/project/) gets a pointer and is no longer updated.
Files only for now (no Deck board or Tables application yet).

Public read-only share of the whole folder (30 Nov): https://cloud.conduction.nl/s/NWt6Q33LjByHRWA . Link a plan file for
upstream readers as `https://cloud.conduction.nl/s/NWt6Q33LjByHRWA?path=%2FPlan&openfile=<file>.md` (anchors don't
work there); raw Markdown via `https://cloud.conduction.nl/public.php/dav/files/NWt6Q33LjByHRWA/Plan/<file>.md`.
The Issues-3 drafts already link this way.

Since 2 Dec 2026 all drafts are posted: tracking issue nextcloud/tables#3419 (the plan overview with every issue), issues #3420-#3481 (frontend assigned to remko48, the rest to rjzondervan to validate), nc-vue meta nextcloud-libraries/nextcloud-vue#9276. Mapping in `~/tables-dev/upstream-prs/posted.json`; posted drafts in `Issues-3/posted/`; overview generator `~/tables-dev/upstream-prs/overview/gen.py` (reads states live).

Related: [[generic-object-linking-concept]].
