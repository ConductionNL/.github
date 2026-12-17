---
name: calculations-resolve-references-as-the-saver-so-a-residents-save-nulls-them
description: "OpenRegister's CalculationOnSaveListener used to resolve references under the saving user's rights, so a resident's (or anonymous) save nulled calculated fields; and the first file listing of an object saved the whole object, with no audit row and no version bump"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 55a83829-5d57-4ef5-a70c-b3bf17e916df.md
  visibility: public
---

2026-10-02/03, dossiq Woo cases withdrawn by a resident through portaliq `/site`: afterwards `statusPublicLabel`, the deadline and `statutoryTerm` were empty.

1. **Calculations read references as the saver.** `CalculationOnSaveListener` looked up `caseType`/`statusType` under the current user's RBAC. A resident (or the anonymous portal user) cannot read them, the lookups came back empty, and the calculated fields were written back as null. Fixed in openregister#4263: references resolve as the system (`_rbac:false, _multitenancy:false`) inside `ReferenceTenantGuard` (saving object's own org, its parent chain, org-less rows, shared master data); an unresolvable reference skips the calculation and keeps the stored value, logged as a `RuleTrace` error.
2. **A READ caused a save.** One case was already nulled before any portaliq write. Cause: the first time anyone lists an object's files and it has no folder yet, `FolderManagementHandler::createObjectFolderById` created it and saved the WHOLE object through `objectEntityMapper->update()`, firing `ObjectUpdatingEvent` and every save-time listener as the reader. That save wrote no audit row and did not bump the version, so the audit trail showed nothing. Fixed in openregister#4276 (folder id is bookkeeping, no object save).

**How to apply:** when computed fields go blank after a non-admin action, suspect the saver's rights before the expression, and remember a GET can have caused the write; the audit trail is not proof that no save happened.

Related: [[a-recompute-that-drops-its-source-overwrites-the-stored-value]] [[site-parity-programme]]
