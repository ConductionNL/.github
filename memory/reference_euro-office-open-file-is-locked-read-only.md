---
name: euro-office-open-file-is-locked-read-only
description: "While a colleague has a Nextcloud file open in euro-office (Nextcloud Office) the synced local copy turns read-only; read the lock from the client's .sync_*.db and never overwrite until it clears and the content is unchanged"
metadata:
  type: reference
  hub: dev-environment
  visibility: public
---
Seen 14 Dec 2026 on `C:\Users\ruben\Nextcloud\ManagmentTeam\20261211_jaarplan_conduction.docx`: `cp` gave "Permission denied" because the file had become `-r-xr-xr-x`. The Nextcloud desktop client mirrors a server-side lock as a read-only file.

Who holds it: copy `C:\Users\ruben\Nextcloud\.sync_*.db` together with its `-wal` and `-shm` to a scratch dir (reading in place gives "disk I/O error"), then `select lock, lockOwnerDisplayName, lockOwnerEditor, lockTime from metadata where path like '%<file>'`. Lock 1 with owner "Nextcloud Office" / editor "eurooffice" means someone is editing online.

Rules:
- euro-office only saves when every editor has closed the file, so the local copy can lag what colleagues see.
- Before overwriting: wait for lock 0, then `cmp` the file against the copy you edited. Only write if unchanged; otherwise merge first. Same pattern as [[check-for-a-parallel-fix-before-building-one]].
- Overwriting a file Word has open locally fails the same way (a `~$` lock file sits next to it).

**A colleague may see an old version after you overwrite.** On 14 Dec 2026 Ruben saw chapter 8 end at §8.4 in euro-office, although the share link served the new file byte for byte. Reopening fixed it. Two causes look the same: the "Origineel" display mode, which hides every tracked insertion, or a document-server session still holding an older copy. Check the served file first (`curl <share>/download` plus `cmp`), then have everyone close the document and reopen it. Changing the docx will not help.

**A tracked-deleted table shows as an empty grid in euro-office** (16 Dec): the header colour and the rows stay, and the text is gone. If the table was itself a pending insertion of yours, remove it outright (insert plus delete nets to nothing). Do not leave it as a tracked deletion.
