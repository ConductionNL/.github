---
name: learniq-po-parent-portal-flows
description: "Learniq primary-school (po) teacher-parent portal flows, 2026-09-30 to 10-05: Ruben's requirements, the five recorded flows, instances :8090/:8091 and their lock, movie artifacts and open items"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  harvested_from: c16bbb9a-fbd5-4a4c-8e6d-f8e40d55819f.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

Started 2026-09-30 on Ruben's ask to test a po flow on a clean install (po example data and config only, teacher-parent contact through the portal). Built and merged by 2026-10-05.

**Ruben's requirements (2026-10-02):** parent portal uses a left menu (top bar too crowded); parents book parent-evening conversations in the portal and the teacher acknowledges; parents read school news in the portal; the child's file has KPI cards for absence and lateness; teachers easily record absence (incl. unauthorised) and lateness; a calendar of upcoming events; the child record filled with report cards, grades, homework; fix all rough patches. Later he picked: pupil names, teacher availability list, parent 'Groups' column, re-record the movies.
**Decisions:** a teacher reads/updates only their own parent-evening reports (part of the pupil dossier, #1570); teachers may still read other groups' data through the API ("kept for now"); school year runs 1 Aug to 31 Jul.

**Flows (Playwright, `learniq/tests/e2e/po-parent-flows.spec.ts`):** parent sees only her own child; absence report round trip; group news; booking plus acknowledgement; calendar. Users: guardian Fatima Hulstkamp with child Vera (Groep 7); staff `po-leerkracht-09`, `po-ib-01`, `po-directeur-01`. Example set: De Wilgenboom only (4,554 objects).
**Instances:** :8090 (`lqtmp-*`) shared, lock file `/home/rubenlinde/memcap-work/po-flow/.instance-8090.lock` (another session ignored it on 2026-10-04 and swapped learniq mid-recording), so recordings moved to own :8091 (`lqmov-nc`/`lqmov-db`, notes `/home/rubenlinde/memcap-work/lq-movie-instance/RESUME.md`, DigiD stub on 4181, must have thematiq enabled).
**Where:** `~/memcap-work/po-flow/` (STATE.md, REPORT.md, heavy.sh), `~/memcap-work/lq-record/STATE.md`, `~/memcap-work/lq-attendance/CONTRACT.md`, clips in `~/memcap-work/po-movie-N/`. Artifacts: round 1 https://claude.ai/artifact/FNFN7ipFPncwZCJ1hDJma4, round 2 https://claude.ai/artifact/9VgbEw63sbLmaKPCp5i9yD, round 5 https://claude.ai/artifact/EgxcLSeU9TPBBG1ifoYGBb.
**Open (2026-10-05):** broker-only parent cannot claim an invitation; hermiq AI tooling ("Leave hermiq open", no API key); lane calls for Ruben to revisit: portaliq #1170 (parent may delete another app's inbox message only when that collection sets `deletable: true`) and #1186 (quiet detail card fleet-wide, dossiq keeps its prompt).

Continued as the portal design work in [[school-design-programme]].

Related: [[site-parity-programme]], [[portaliq-read-state-while-integriq-sends-relaystate]]
