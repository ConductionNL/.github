---
name: a-register-or-seed-change-without-an-app-bump-never-reaches-existing-installs
description: "A register version bump (RBAC rules, schemas) without an app version bump never re-imports on any existing install, and shipped seed objects and packages were skipped on upgrade too; gate-120 (.github #851) now refuses a register bump without an app bump"
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-openregister-and-ui
  harvested_from: 47dfbae6-4ab7-4e69-8834-7d260b08c51c.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Zuiddrecht live round 2, 14 Oct 2026: the access fixes portaliq #1549 and pipelinq #2471 were merged and on the mounts, yet a fresh resident still read 96 tickets and 49 clients. Both raised the register version but not the app version. Nextcloud only runs the import repair step on an upgrade, and the upgrade only runs when `info.xml` `<version>` changes, so the new rules never reached the database. That holds for every customer install, not just :8080. My earlier "no extra bump needed" was wrong. Fixed with app bumps (portaliq #1562, pipelinq #2479).

- **gate-120** `register-version-needs-app-version` (.github #851, merged 15 Oct) now refuses this.
- **Seeds and packages:** a case type in a shipped seed that failed to import stayed marked done and later upgrades skipped it (fixed openregister #4635). dossiq packages skipped rows already present, so a newer package version changed nothing (dossiq #3923, #3958: untouched rows now refresh, locally edited rows are kept and logged). The Woo package rows only refresh when that package's own version rises.
- **Import replaces the rights block:** Ruben decided (14 Oct, openregister #4618) that on import the file's `authorization` block always replaces the stored one.
- **Trap:** `occ openregister:descriptors:list --import=<slug>` used to import the SAMPLE (mock) register; since #4618 `--import` loads the real register and `--mock` loads sample data.

**How to apply:** every PR that changes a register, seed or package must also bump `info.xml`; verify on the instance by probing as the affected user, not by reading the file.

Related: [[a-new-schema-property-is-not-live-until-an-upgrade]] [[occ-upgrade-is-the-only-thing-that-runs-a-repair-step]] [[or-empty-authorization-block-is-open-omission-closes]]

Addendum 27 Oct 2026 (Zuiddrecht): shipped register seeds that carry no `@self.version` (dossiq's status types) were skipped on every import because "1.0.0" equals "1.0.0", so 190 of 246 status types stayed without their `phase` (e.g. `omgevingsvergunning-ontvangen` stored at 0.0.2 with no phase). OR #4903 remembers a hash of each seed's shipped content (`imported_seed_hashes_<app>`), writes the seed when the content changed, and only fills missing fields when no hash is known; #4935 stores the hash only after the write succeeded (a refused fill-in was never retried). Final statuses carry no phase in any shipped seed, so the target is every non-final status (188), not 246. Package rows that predate the shipped-set ledger needed dossiq `r32/shipped-rows-adopted-over-local-changes` before `--over-local-changes` would adopt them.

- Earlier finding, 5 Oct 2026 (shillinq lane 38, #1890): seven shillinq schemas had changed since 2 Oct without a version move, so the dunning work never reached :8080. Background jobs are also registered only on upgrade.
- The release workflow moves `<version>` only on the tag, in a release PR that is closed unmerged. A workflow release PR can even carry a version lower than development's.
- shillinq #1890 added `tests/Unit/AppInfo/RegisterVersionMovesAppVersionTest.php` with `tests/fixtures/register-versions.lock.json`.
- Fleet check: humaniq had 51 and decidiq 60 register commits since their last version move.
- To force a re-import: `POST /apps/<app>/api/settings/load` (admin) or `occ maintenance:repair`.
