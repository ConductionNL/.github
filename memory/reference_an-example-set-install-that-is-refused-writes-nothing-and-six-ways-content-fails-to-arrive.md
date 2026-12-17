---
name: an-example-set-install-that-is-refused-writes-nothing-and-six-ways-content-fails-to-arrive
description: "One refused value rejects the whole example set, and content that is accepted can still fail to arrive or be kept for six traced reasons."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Traced during REFRESH-6 to REFRESH-8 (26-27 Oct 2026). Read `exset-install.log` for "Refused", "Not written", "Written but not kept", "Not on the instance" before judging any board.
- **Refused as a whole:** one invalid value (a schema `"type": "geo"`; a letter direction `"outbound"` where the schema says `outgoing`) refuses the entire set, so every later "is X on :8080" check reads as a data fault. Valid geo spelling is `{"type":"object","format":"geo:point"}`.
- **Required register at an unchanged version is never re-imported:** `ExampleSetPrerequisites::ensureRegisters()` skipped registers already present, and an import at the same version does not rewrite stored schemas. Bump the register and schema versions; `schema:reset-to-shipped` could not repair it (OR #4897 re-imports a register that is "behind").
- **Content check ignored vocabulary:** the import compared properties/required/authorization only, so a new `partyKinds` entry looked like no change (OR #4944).
- **A repair step undid the import:** dossiq `SyncCaseRoleVocabulary` wrote a hard-coded kinds list onto the case schema after every import and removed `colleague` again (dossiq #4685).
- **Read-back proof false positives:** a translatable `{nl,en}` field reads back as one language string (OR #4954); job-owned fields (a health check rewrites `status`, `checkedAt`) and values another step rewrites (packages re-imported `--over-local-changes`) are "written but not kept" until a held change follows its declaration (OR #4893).
- **Typed values:** an app-config entry for an integer key needs `type: int` or Nextcloud's typed app config refuses text (OR #4886).
- **Undeclared fields are dropped:** a field the schema does not declare is accepted but dropped on install (supplier `description`, tenantMandate `terms`), so 0 refusals on an instance whose schema predates the new fields proves nothing. Keep such data PRs as drafts until the app batch adding the fields is merged and loaded. Declared-field checker: R20/DQ-REVIEW-A/tools/check_exset.py.
- A refusal can also mean the :8080 openregister checkout is behind (22 Oct: 40 commits behind, missing #4754).
- **Unit tests do not prove imports:** on 6 Nov 2026 the overnight window stopped because new case-type examples (dossiq#5270) were refused on import while 4,826 vitest tests were green. Prove data PRs with the window's own import check (guarded-check.sh) before merge; a lane's "never imported" warning is a merge blocker.
- Match cross-references on a unique key, never a title (:8080 holds leftover duplicates).
**How to apply:** after a refusal fix the named value, then redeploy and re-run the data step before re-measuring anything.

Related: [[openregister-example-set-loader]] [[a-register-or-seed-change-without-an-app-bump-never-reaches-existing-installs]] [[or-application-schema-drops-unknown-write-fields]] [[demo-fixture-dates-must-be-offsets-not-dates]] [[an-empty-string-enum-value-stored-as-null-failed-every-edit]] [[fix-deploy-then-measure-rounds]]
