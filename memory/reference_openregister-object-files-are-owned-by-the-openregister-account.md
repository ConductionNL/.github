---
name: openregister-object-files-are-owned-by-the-openregister-account
description: "Before openregister#4316 an object's files lived in the saving user's home and every other reader got 200 with zero files; since #4316 (Oct 2026) the openregister account owns every object folder and file access follows the object's own read/update rights."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

**The old defect (code at e80cd62bec):** `FolderManagementHandler::getUser()` created object folders in the session user's home; the hand-over to the `openregister` account relied on `$storage->chown()`, which no Nextcloud storage implements (a no-op); the share to other readers was a TODO; and `FileService` swallowed the refusal, so any other reader got HTTP 200 with zero files. Live symptom: integriq's intake account stored DSO and Open Formulieren attachments that handlers and even admins could not see, and the copy to the case failed. External report: openregister#4165.

**Since openregister#4316 (decisions by Ruben 2026-10-04):** the `openregister` account (unlimited quota) owns every managed folder; reading a file needs `read` on the object, any change (delete included) needs `update`; refusal is 404 on read, 403 on change. Files leave the saver's own Files app (an opt-in share back is a follow-up). A repair step moves existing folders keeping file ids on local storage only; on S3 or other backends it refuses and tells the admin.

**Office editing:** OpenRegister issues a guest-type WOPI token itself (owner `openregister`, editor = acting user, canWrite = object update AND file editable). This uses richdocuments internal classes, not OCP; openregister#4340/#4345 pin it with a daily CI contract test against richdocuments 12.0.1, 11.1.2 and latest (10.x/9.x not covered). nextcloud-vue#1313 added the "Open in Office" link in the files tab.

Related: [[a-write-without-a-session-is-refused-by-openregister-and-the-endpoint-still-answers-success]]
