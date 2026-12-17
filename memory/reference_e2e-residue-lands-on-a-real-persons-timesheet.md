---
name: e2e-residue-lands-on-a-real-persons-timesheet
description: "A spec that books hours as admin leaves them on admin's real timesheet; \"harmless leftover rows\" was false, and a throw inside expect.poll ends the poll"
metadata:
  node_type: memory
  type: reference
  originSessionId: 6dd7d729-c1e7-4fb0-9e2e-ca278a033932
  modified: 2026-09-11T13:51:11.453Z
  hub: hub_tests-e2e-playwright
  visibility: public
---

**Test rows are not inert when a listener aggregates them.** dossiq's
`case-hours-leaf.spec.ts` booked 2.5 h per run through humaniq, and its comment
said the entries were harmless because the case they pointed at was gone.
humaniq files every TimeEntry onto the ACTING USER's monthly timesheet and
recomputes its total from them. Measured 2026-09-11 on the shared :8080: four
runs (not all mine) had put **10 hours on admin's real September timesheet**,
12.5 h of which 2.5 real, every entry pointing at a purged case.

🔑 **Ask what AGGREGATES a row before calling a leftover harmless.** A dangling
foreign key is not the damage; the total it feeds is.

🔑 **Archival records CAN be removed now**: `occ openregister:objects:purge
<uuid> --force --apply` (openregister#3428). dossiq's e2e reaches it via
`NEXTCLOUD_CONTAINER=nextcloud`; without that env var globalSetup throws
`OccUnavailableError` before any test runs. "It is archival so we cannot clean
up" is out of date.

🔑 **A throwing assertion inside `expect.poll` ends the poll on its FIRST try.**
`readFigure` asserted the figure was a number; the leaf prints `–` while its
fetch is in flight (its rule for "not known yet"), so the poll meant to wait out
that race died on it instead. Use a non-throwing read (return NaN) inside the
poll, and make a one-shot read itself poll until a number appears.

🔑 **`page.goto` / `page.reload` default to `waitUntil: 'load'`**, which on a
heavy page under a shared, loaded instance outran 30 s while the DOM was ready.
Use `domcontentloaded` + an explicit timeout; the widget expect after it is what
proves the render.

Four defects, all invisible while the spec was gated off in CI. A test that has
never run has not been tested. Fixed in dossiq#2510. See
[[a-guard-test-must-be-mutation-checked]] · [[a-green-instrument-is-not-a-present-feature-adr-115]].
