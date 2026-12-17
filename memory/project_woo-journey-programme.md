---
name: woo-journey-programme
description: Woo citizen journey J1-J6 across opencatalogi/portaliq/pipelinq/dossiq: built, e2e green, 21 PRs merged, films in a review artifact (2026-10-02)
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---
Ruben's goal (30 Sep - 2 Oct 2026): validate portaliq against a Woo flow (publish, find, collect in own dossier, ask, request, saved-search alerts), "done, tested, merged, and a movie of each flow in an artifact".

State 2 Oct ~07:20: DONE. 21 PRs merged (openregister #4229; opencatalogi #1706 #1712 #1720; pipelinq #2126 #2128 #2130 #2136; dossiq #3230 #3232 #3234; portaliq #1001 #1003 #1021 #1031 #1035 #1036 #1050 #1067). Woo e2e (portaliq tests/e2e/woo-journey.spec.ts) green on merged code. Review artifact with 6 films: https://claude.ai/artifact/AjZiKmV3yinM7FsURnwj3X (7 films on /site; the earlier AXmM6… page is on the other account) (source ~/memcap-work/woo-journey/movies/review/woo-journeys.html; recorder ~/memcap-work/woo-journey/movies/record.mjs; ledger ~/memcap-work/woo-journey/STATE.md).

**Why it mattered:** the e2e passed at the API level for days while five resident/employee screens did not exist and the inbox never showed portaliq's own notices; filming the flows found what the e2e could not ([[the-instrument-answers-about-something-adjacent]]).

**How to apply:** for any "is this flow done" question, film or screenshot it through the real UI, not only the API e2e. Open follow-ups (notice link to raw API, bilingual receipts, hydra C3 text, tilburg-woo-ui #460, OR names lookup for non-admins) are listed at the end of the STATE file. Related: [[portal-edit-programme]].

**Ruben's decisions (AskUserQuestion, 30 Sep to 1 Oct 2026):** the personal dossier is for signed-in residents, shareable through a read-only revocable link, and stored in opencatalogi; both publishing paths stay (dossiq for Woo-verzoek decisions, opencatalogi batches for active disclosure, which must create real publications); alerts go by inbox and e-mail only (Berichtenbox dropped because it needs a BSN and no BSN is stored); default alert frequency daily, with immediate and weekly as options; the employee converts a question into a Woo-verzoek; specs first, then build; all films on the Vue site, never the old React portal. Later rounds (3 to 7 Oct): pipelinq tickets keep their archival rule (no delete; DELETE answers 403, so recorder runs must use unique subjects instead of cleaning up); an object without a date sorts at its creation date (openregister#4283); inbox notices show named links ("Bekijk de publicatie") instead of raw URLs (portaliq#1158); the recorder, portal seed and Tilburg setup now live in hydra `scripts/films`, `scripts/portal-seed`, `scripts/tilburg-woo-ui` (hydra#734). Correction: the final review page is https://claude.ai/artifact/AXmM6WZLASXuNEEMwuwjnn version 7 (7 films, 40 PRs over six rounds), owned by the first account again. E2e run needs `PORTALIQ_E2E_ALLOW_SHARED_INSTANCE`, `PORTALIQ_E2E_CONTAINER=nextcloud`, `PLAYWRIGHT_BASE_URL=http://localhost:8080`, `WOO_E2E_DOSSIQ_PUBLISH=1`; J6 with a daily search skips before 07:00 and a skip reads green, so the "J6 at any hour" test (immediate search) is the one to read.
