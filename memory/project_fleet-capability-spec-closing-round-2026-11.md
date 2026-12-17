---
name: fleet-capability-spec-closing-round-2026-11
description: "Ruben's 11-13 Nov 2026 drive to spec and draw every capability of the 20 fleet apps: 4,244 rows from 15% to 100% strict-recorded refs, 3,686 UI rows on a live board; strict measure, audits, backlog and ledgers in ~/memcap-work/build-all/coverage/"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: 726ab783-c245-417f-a019-4e0b46e189f6.md
  harvest_run: 2026-11-30-0900
  visibility: public
---

- Goal (11 Nov): "make sure all screens for all apps are designed and all capabilities covered" plus "open specs for all capabilities"; 13 Nov: "another lane is building, the only thing we need to do here is specing and designing".
- Tool: `coverage/tools/v2/measure_v2.py --strict --prov DIR` (parser `strictref.py`; runners v2-strict/bin/run_final.sh, run_1113.sh). The lenient mode counted a ref once its directory existed; strict was far lower at first (decidiq 58%, launchpad 83%, mostly `;`-joined strings and bare names). Read openregister from `main` (development frozen since the 9 Nov move).
- Progress: 629/4,135 (15%) on 11 Nov (`FLEET-REMEASURE-2026-11-11.md`, `gaps-<app>.json`); 99.9% on 12 Nov; 4,243/4,244 on 13 Nov (last one waits on openregister #10111 in the integrator queue). Gallery 1,536 boards. Build state 13 Nov: 2,928 built, 1,117 specified/planned, 198 building.
- Audits `AUDIT-1112-<app>.md`: newest links least accurate; built overclaimed up to 19% (portaliq); buildiq boards 30% partial.
- Ledgers: `FLEET-FINAL-2026-11-13.md`, `BUILD-BACKLOG-2026-11-12-final.md` (11,859 open tasks in 1,672 changes), DECISIONS.md 389-412, `VERIFY-FOR-RUBEN.md`, `VERIFY-BOARDS-<app>.md`, `CODE-DEFECTS-FROM-VERIFY.md`, `OBSOLETE-<app>.md`, `PLATFORM-WORK-openregister.md`, `PROVIDER-ROWS.md`.
- Tool quirk: build-inventory counts only the first `built.plan` item as cover.
- Left: older spec files failing strict in hermiq, thematiq, launchpad, openregister; open for Ruben: decidiq `POST /api/proxies` unfinished IDOR fix with no caller, planninq int-mobile, buildiq ai-external-agent-builds.

**Why/How to apply:** the next phase is building from the backlog; start from the strict measure and these ledgers, not lenient percentages.

Related: [[build-all-programme]], [[ui-design-coverage-round-nov-2026]], [[a-strict-ref-that-resolves-does-not-say-the-row-is-specified]], [[every-capability-needs-a-recorded-requirement-and-built-must-be-backed-by-code]]
