---
name: views-list-returns-every-private-view-to-administrator-group-members
description: "openregister's views list added every view an administrator can reach, so any user in the Nextcloud admin group saw other users' private views as 'shared with me' with write access."
metadata:
  type: reference
  node_type: memory
  hub: hub_gates-defects-behind-green
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

27 Oct 2026: admin's private "Termijn deze week" (owner admin, isPublic false, sharedWith []) showed in Pieter's "Gedeeld met mij" and pushed a side panel down 52px. Cause: `ViewMapper` list query includes administrator-reachable views; Pieter is in the `admin` group (`occ user:info pieter`). The spec says a list holds only own, shared and public views. Fix openregister #4978 (list leaves out views the view does not grant the caller; open, update and delete by id still work for admins). Not a register object: it is a row in `oc_openregister_views`, so purge it through `DELETE /apps/openregister/api/views/<uuid>`, not objects:purge.
**How to apply:** when a test user sees "someone else's" data, check admin-group membership of the test user before suspecting sharing queries (see also the persona-tester false-positive memory).
