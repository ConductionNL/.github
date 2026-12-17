---
name: dossiq-register-fragments-need-their-schema-digest-entry
description: "A dossiq PR that adds or changes a register schema fragment must regenerate the schema-digest file, or a PHP schema test goes red on development for everyone; the empty digest 4f53cda1... (SHA-256 of `[]`) is normal for fragments that only add to a schema defined elsewhere."
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

17 Oct 2026: dossiq #4028 and #4029 were merged on touched tests only; two new register files shipped without their recorded schema digests and the PHP schema (floor) test failed on development for every lane. Fix PR #4044 regenerated the digests from fresh development.
- Both new entries carried 4f53cda1..., the SHA-256 of `[]`. That looked wrong but is normal: 60 entries on development carry it, all fragments that only add to a schema defined elsewhere.
- #4050 changed the case-sharing schema without the digest file in the diff; it bumped caseShare to 1.2.0 and regenerated before merge.
- Tool: `php tools/schema-version-digests.php` (writes tests/schemas/schema-version-digests.json); the guard is `SchemaVersionFloorTest::testTheRecordCoversEveryShippedSchema`.
- shillinq's sibling guard `RegisterVersionMovesAppVersionTest` wants a newer info.xml version plus a tests/fixtures/register-versions.lock.json entry when a schema version moves; with the mount's info.xml skip-worktree a lane committed the bump through the index (`git update-index --cacheinfo`) so the instance did not demand `occ upgrade`.
**Why:** the digest test runs only in the full PHP suite (`composer check:strict`), which the lighter screens local-green skipped.
**How to apply:** any PR touching dossiq register files runs the full `composer check:strict` before merge and has the regenerated digest file in its diff; an empty-array digest on an add-only fragment is not a bug.

Related: [[parallel-branches-must-not-share-a-register-version]] [[frag-hash-version-gate-is-a-coin-flip]] [[a-version-move-on-the-mounted-checkout-takes-8080-down]]
