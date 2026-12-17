---
name: the-object-store-save-is-a-put-so-a-form-edit-wipes-unedited-keys
description: "dossiq's object store saveObject sends a PUT that replaces the whole row, so editors that rebuild a row from their form dropped keys the form does not show; write the stored row with the edited keys laid over it, or PATCH only changed keys."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

2026-10-20 BLD-Dq-D found the statuses editor (StatusesTab) lost `capacity`, `phaseTermDays` and `phaseTermShare` on every edit and on drag reorder.
- Fix in dossiq: `mergeOntoStored(stored, changes)` in `src/utils/statusTypeForm.js` (also strips `@self`); reorder writes only `order` per moved row.
- The property form was safe because its edit form starts from the stored row.
- nextcloud-vue got `patchObject(type, id, changes)` (PATCH, OpenRegister has an `objects#patch` route) and `utils/saveEdited.js` (PATCH only changed keys); with PATCH-only a hidden field keeps its stored value, so `clearWhenHidden: true` is needed to null it.
**Why:** a silent data loss that no unit test of the form catches.
**How to apply:** any editor that edits a subset of an object's keys must start from the stored row or PATCH changed keys; add a test that an unedited key survives a save.
