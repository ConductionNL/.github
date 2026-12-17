---
name: a-config-import-retried-after-a-500-duplicates-its-objects
description: "OpenRegister's per-configuration import can answer 500 and still write rows; a fallback import that runs anyway writes them again, and the duplicate slug then 500s the detail route"
metadata:
  type: reference
  node_type: memory
  hub: or-gotchas
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

11 Sep 2026, learniq E2E: `GET learniq-Regulation/AVG` returned 500 (`MultipleObjectsReturnedException`) because two Regulation objects shared slug `AVG`. The seed held one and the seeder dedupes (a probe showed schema-slug resolution is case-insensitive, so the seeder would have skipped it).

Real cause: the E2E setup called `configurations/9/import` (answered 500 but wrote objects) and then unconditionally `configurations/import` (200), which wrote everything again.
- Fix: run one route, the other only as a genuine fallback; add a post-seed check that reports identifiers resolving to more than one object.
- An ambiguous identifier otherwise surfaces only as "An unexpected server error occurred" (openregister#3590).

**How to apply:** treat a 500 from an import as "maybe partly written"; never chain a second import after it unconditionally.
