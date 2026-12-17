---
name: a-removals-waiver-is-not-permission-to-delete-the-page
description: "menu-layout removals hide an entry and keep the page; a removalsReplacedBy target proves where the user lands, never what they can do there, and type:index vs type:custom decides which"
metadata:
  node_type: memory
  type: reference
  originSessionId: 14950059-ee3a-4cc5-9545-e85698e9eb4f
  modified: 2026-09-02T09:20:39.041Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

**`removalsReplacedBy` names where the entry's user should go next. It is NOT
evidence that the page behind the entry is redundant.** Asked on 2026-09-02 to
"make the removals permanent" in dossiq, I checked all 15 and only 5 could go.

🔑 **The test is the page's `type`, and it is mechanical.**

- **`type: index` IS replaceable.** The page is a list over a register and a
  schema, so another list over the same register and schema with the same
  narrowing returns literally the same rows. `Bezwaren` and `Beroepen` were each
  `type: index` over register `dossiq` / schema `case` narrowed only by
  `filter: { caseType: <uuid> }`, and `Cases` carries the same register, the
  same schema and the same field via `folderSidebar.filterField: caseType`.
- **`type: custom` is NOT.** A page is custom *precisely because* the standard
  types cannot host what it does, so a waiver naming `Cases` covers the landing
  spot and not the capability. Both custom pages in that list failed the waiver:
  - `SubstitutionAdmin` -> `Cases`: `Cases` carries ONE of its five abilities
    (`bulkActions` has `reassign`). Register-on-behalf, revoke, the substitution
    list and capacity-stamped action inspection have no home on an index. **The
    page's own `_note` said so** and I nearly deleted it anyway.
  - `CaseMap` -> `Cases`: `viewModes: [table, cards, map]` + `mapConfig` covers
    the presentation; the `case-map-overview` spec's rectangle / polygon /
    wijk-buurt selection scenarios have no counterpart.

🔴🔥 **A waiver can also point AT the page it supposedly replaces.** `Analytics`,
`TermijnDashboardMenu` and `ProcessMiningDashboardMenu` waive to `Reports`, and
the `Reports` page's three cards route straight at those three pages. Deleting
them would have left `Reports` with three dead cards. Check whether the
replacement *links to* the thing you are deleting before deleting it.

⚠️ **Cross-app waivers (`<app>:<Page>`) are unverifiable by the gate and the
target may not have shipped.** `TenantsMenu` -> `openregister:organisation` and
`BezwaarCommitteesMenu` -> `decidiq:GovernanceBodies` both stay routable for
that reason.

## What made the deletion safe for the four that went

Not the waiver. Independent evidence that the page showed nothing:
`/bezwaren` and `/beroepen` filtered on caseTypes sitting under
`_caseTypes_disabled` in `lib/Settings/bezwaar_seed_data.json`, so they listed
zero rows in every install, and `tests/e2e/workflows/complaints-bezwaar.spec.ts`
had been `describe.fixme` on exactly that ground since procest#675.

🔑 **Keep the `:id` detail routes.** Deleting `Bezwaren` while keeping
`BezwaarDetail` is coherent: the list screen goes, every stored deep link and
every audit context naming the id keeps resolving.

🔑 **A landing page is only as alive as its cards.** `BezwaarBeroepOverview` had
four, two already retired by an earlier change and two by mine, so all four
resolved to nothing. Grep the card `route`s against the merged page id set
(manifest.json + every `manifest.d/*.json`) before assuming a page still works.

Related: [[probe-the-spa-catch-all-do-not-grep-routes-php]] ·
[[retiring-a-menu-entry-breaks-the-e2e-that-asserts-it]] ·
[[a-gate-finding-is-a-question-not-an-instruction]]
