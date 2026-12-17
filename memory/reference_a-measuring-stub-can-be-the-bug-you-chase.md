---
name: a-measuring-stub-can-be-the-bug-you-chase
description: "LIVE-Dq's screens-diff stubbed /api/setup/status as 403 on every board (to keep the setup wizard from popping over app pages); on admin pages that fake failure WAS the 'empty Voorbeeldgegevens step' two lanes chased for hours (18 Oct 2026). Check the measuring tool's own request stubs before blaming app or library."
metadata:
  node_type: memory
  type: reference
  hub: hub_ci-lies
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-18T12:06:57.584Z
  visibility: public
---

Screens round 13/14, 18 Oct 2026. The dossiq setup wizard's "Voorbeeldgegevens" step measured empty ("Er valt hier niets te kiezen") on every LIVE-Dq round since batch 3. BLD-Dq-I chased it for hours:
- a frontend mapping bug;
- the publicPath line;
- a stale browser cache;
- a fast-click timing race;
- a library retry gap (filed as item 41).
None of it reproduced in a vitest with the real component and the real payload. A trace with LIVE's separate console tool (no stubs) showed the cards fine.

The cause was the measuring tool itself. `screens-diff.mjs` (line 79), under the `--skip-first-run` flag that `measure.sh` passed for every board, routed `/apps/dossiq/api/setup/status` to a fake 403, so the first-run wizard wouldn't pop over app pages. On the admin page that fake 403 is exactly a failed status read, which renders the empty-choice note. The same stub caused DqBeheerinstellingen's "We konden de status van de eerste keer niet lezen".

**How to apply:**
- When a symptom shows only under the measuring harness and not in a trace or test, list the harness's own route stubs, flags and fixtures first.
- A stub that suits one page class (app pages) must be scoped to it. measure.sh now leaves --skip-first-run off for /settings/*.

Related: [[the-instrument-answers-about-something-adjacent]], [[screens-match-count-reads-only-the-newest-row]].
