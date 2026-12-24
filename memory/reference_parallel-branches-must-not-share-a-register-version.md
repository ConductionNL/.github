---
name: parallel-branches-must-not-share-a-register-version
description: "When several open branches bump the same app register or schema version (dossiq register 0.20.x, case schema 1.4x.0), the later merge must take the next number that no open branch and no development claims, or OpenRegister skips re-importing the change on instances already at that number"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 996cca68-a7f2-4025-a6d0-7b37ec4d98fc.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Seen repeatedly 2026-10-09 to 2026-10-11 in dossiq: almost every PR that touched `lib/Settings/dossiq_register.json` bumped the register version (0.20.21 to 0.20.32) and often the `case` schema version. Parallel lanes picked the same numbers: at one point four open branches all claimed case schema 1.41.0, and merges of development conflicted on the version lines.

The rule the lanes followed: on conflict keep both changes and move to the next number that neither development nor any open branch claims (e.g. 0.20.28 when development had 0.20.27; case 1.42.0 when four branches held 1.41.0), then regenerate `tests/schemas/schema-version-digests.json` with `php tools/schema-version-digests.php` and update the version in the change's proposal and tasks. Reusing a number an instance already has means the upgrade sees no newer version and the change never imports there.

**How to apply:** before pushing a register or schema bump, check development and the open PR branches for the highest claimed number (`git log origin/development -p -- lib/Settings/<app>_register.json`, plus `gh pr list` diffs). Authorization-only changes do not change the digest, but still bump the register version.

Related: [[annotation-only-schema-change-never-deploys]]

- 18 Sep 2026, dossiq parity/round2: when two branches write the SAME bumped number, git merges the identical line with no conflict and nothing reports it. Examples: #2927 and #2932 both on 0.20.0; #2923, #2937 and #2936 on 0.20.3.
- The importer still re-imports when properties, required or authorization differ, so the version bump matters only for the other keys (configuration, linkedTypes). #2942 added a digest drift test over that blind spot.
- Rule from then on: bump only when a migration or import threshold depends on the number. When the version line is the only conflict, take the base value.
