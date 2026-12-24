---
name: the-instrument-answers-about-something-adjacent
description: "The recurring shape behind a day of wrong measurements - the instrument answers confidently about something next to the question, so ask the authority directly and keep a control"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ca61e267-179c-409e-98cb-52b170c100e9
  modified: 2026-09-12T14:09:05.309Z
  hub: hub_ci-probe-design
  visibility: public
---

Three wrong measurements on 2026-09-12, in unrelated areas, with one shape.

**The merge gate.** I decided which checks were "critical" by watching which
ones ran on PRs, and briefed an agent with that list. Wrong. The authority is
the repository's RULESET, and classic branch protection does not surface it:
`gh api repos/<o>/<r>/rules/branches/<branch>`. The real gate was one approving
review plus four checks (`Hydra Gates`, `PHP Quality (lint|phpcs|phpstan)`),
with no E2E, no PHPUnit, no Quality Report. Thirteen PRs reported as blocked on
absent critical checks were not blocked on them at all, and eight were green on
everything actually required.

**The coverage number.** Credited CITATIONS is adjacent to coverage, not
coverage. 307 citations resolved onto 168 distinct scenarios, so the citation
count reads ~1.8x high, and it moves in three directions that look identical
from outside ([[three-directions]] is recorded in dossiq's remeasurement note).

**The create response.** OpenRegister's POST echoed `serviceTarget: "P14D"` and
a fresh read showed the property gone: it is declared in no schema and was
silently dropped. Anything asserting on the create response calls that a pass.

**The citation extractor.** A comment EXPLAINING a withdrawal spelled the
`@e2e` directive out in prose, with a line break after it, so the extractor
read the target as `//` and counted the paragraph as a citation naming a file
that does not exist. Asked "is this a citation", it answered "does this text
contain the token". Prose about citations was counted as a citation.

🔑 **In all four the instrument answered confidently about something NEXT to
the question.** Not an error, not a blank, not a refusal. A number.

## The same shape in our own product, not just our tooling

2026-09-12, dossiq's Documents tab bulk action. The widget selected
`zaakinformatieobject` rows, so `selectedIds` were JOIN ids, while both bulk
endpoints resolve `informatieobject` ids. Every item came back
`success: false`, both documents stayed `draft` — **and the dialog said "Bulk
action applied".**

That is the competitor pattern catalogued the same day (Redmine returning 204
for a discarded write, osTicket redirecting to a 200 page) appearing in our own
code. A toast is a confirmation, and a confirmation about the wrong thing is
indistinguishable from a correct one.

🔑 **The e2e caught it only because it read `status` back from the register.**
A test asserting the toast would have passed. And its unit test could never
have caught it: it passed `['doc-1','doc-2']` and asserted the same strings
back, with `generateUrl` stubbed as identity so every `{placeholder}` vanished
— a tautology over a stub.

**How to apply:** never assert a success message as evidence that a write
happened. Read the written state back from the store. A UI that reports success
is a UI-level create-response echo.

**How to apply, both halves:**

1. **Ask the authority directly.** The ruleset API, not observed checks. The
   distinct-scenario set, not the citation count. A fresh read, not the write's
   response.
2. **Keep a control that can distinguish the answers.** `serviceTarget` was
   only publishable as a defect because `suspensionAllowed` survived the same
   write, separating "the platform dropped this property" from "the save
   failed". A measurement with no control cannot tell its own failure from its
   subject's.

Related: [[hub_ci-lies]], [[the-shared-checkouts-are-stale-and-tools-read-from-them-lie]], [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]],
[[a-comment-claiming-coverage-elsewhere-stops-anyone-looking]].

## A fifth case, and I published it before checking (2026-09-13)

Chasing the calendar-event defect I ran:

```sql
SELECT count(*) FILTER (WHERE firstoccurence IS NULL) FROM oc_calendarobjects;
-- 182 of 219
```

and reported, in two GitHub issues, a PR body, a commit message and to Ruben, that **182 of 219 calendar objects were already broken**. Splitting by the column I had not asked for:

```
 componenttype | total | no_start
---------------+-------+----------
 VTODO         |   182 |      182
 VEVENT        |    40 |        0
```

Every one is a **VTODO**, which carries `DUE` and no `DTSTART` and is correct that way. The real count of broken VEVENTs was **one**: the event my own test had just created. `firstoccurence IS NULL` answers "has no start", which is a fault for a VEVENT and normal for a VTODO — the query could not tell me which I was looking at, and I never asked.

🔑 **Same shape as the four above, with a new lesson attached: I had already published it.** Correcting it took five edits across three repos, one of which needed a follow-up commit because a force-push guard blocked rewriting the branch.

⚠️ **Before a number goes in an issue, a PR or a commit message, split it by the dimension that would falsify it.** Here: component type. One `GROUP BY` would have caught it, and it cost nothing — I ran it later, in seconds, and only because the fix touched the projector.

⚠️ **A second miss the same hour, same shape:** I queried `oc_openregister_objects` for fixture residue, got `0`, and told Ruben the instance was clean. That table holds **zero rows on this instance** — objects live in per-register `oc_openregister_table_<r>_<s>` tables. The sweep, which reads through the API, said 176. **An empty table answers every question with "none".** Ask the API, which is what the product uses.

⚠️ **One app can hold THREE catalogues, and the obvious one is the wrong one.** 2026-10-04, portaliq: a lane reported 16 strings a Dutch resident reads in English on the inbox, publication and shared-dossier pages, each verified absent from `portaliq/l10n/nl.json`. All 16 were translated. `l10n/nl.json` is the NEXTCLOUD APP catalogue, used by the admin UI; the site renderer never reads it. The site reads `src/shared/i18n/nl.json` through `createTranslator(locale)` (exposed in components as a `t()` computed) and per-page files like `src/site/pages/inbox/strings.js` through `tr()`. **Find the helper the component actually calls, then find ITS catalogue**, before saying a string is untranslated. The absence was real; the catalogue was not the one in use.

⚠️ **TWO SPA URLS CAN SERVE THE BYTE-IDENTICAL SHELL, SO NO HTTP PROBE CAN TELL THEM APART.** 2026-10-04, learniq/portaliq: an e2e step navigated to `/apps/portaliq/site?portal=X` (the CMS page slot) believing it was the signed-in home, which is the contributed route `/mijn`. The portal had no CMS page, so a signed-in trainer got "Pagina niet gevonden" while her own menu said "Ingelogd als …". Both URLs return **the same 4,336-byte SPA shell**: the difference is decided entirely in the client router (`ACCOUNT_ROUTE = '/mijn'`, `isAccountRoute()`). curl, a status code and a byte count all say "fine" for the wrong URL. **Only a browser run can distinguish two routes of the same SPA**, so a route assumption is never verified server-side, and a step that only ever skipped has never had its navigation exercised at all.

Related: [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]], [[hub_tests-that-cannot-fail]].
