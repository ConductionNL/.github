# ADR-112: Reports are one page of cards, in the footer, in every app

## Status

Proposed — refines [ADR-044](adr-044-menu-architecture.md) (menu architecture)
and [ADR-110](adr-110-app-navigation-contract.md) (navigation contract) with a
fifth placement rule. Depends on the `reports` page type in
`@conduction/nextcloud-vue` (nextcloud-vue#893).

## Date

2026-08-31

## Context

Reports arrive one at a time. Each one is small, each one is obviously a menu
item, and the menu is where the last one went. So a Reports branch grows an
entry per report and never loses one.

Measured across the fleet on 2026-08-31:

- **shillinq** declares **96 report types** plus seven separate report menu
  entries (EMU reporting, Variance Report, Consolidated Report, Destruction
  report, IV3 reports, SiSa reports, Reporting & Compliance). It had already
  found the answer on its own: `ReportingComplianceOverview`, one page with
  cards and a category filter, built from what its own source calls "the
  menu-IA audit REPORTS verdicts so the whole report surface lives on one cards
  page". Six of its seven report menu entries never moved onto it.
- **dossiq** declares Reports as a menu PARENT at order 55 in the main nav,
  with report children beneath it, in the middle of the operational entries a
  case handler uses all day.

Two problems, not one.

The first is the submenu. A branch with 96 leaves is a scroll, not a
navigation, and a menu item can carry a label and nothing else: no description,
no category, no count. A reader looking for "the one about overdue invoices"
has to already know its name.

The second is placement. Reports are not an operational surface. A case handler
opens Cases and Work queue all day and a report occasionally. Sitting Reports
among the daily entries costs the daily entries the top of the list, and it
varies per app, so the same product has a different shape in every app.

shillinq proving the cards page and then not finishing the move is the useful
signal here: the pattern is right, and "each app decides" is what left it
half-done in the app that invented it.

## Decision

### 1. Every app declares exactly one Reports page, of type `reports`

An app that has reports SHALL declare one page of `type: "reports"`, whose
`config.cards[]` names each report. The page type lives in
`@conduction/nextcloud-vue`, so no app writes the component.

A card carries what a menu item cannot: a label, a description, an icon and a
category. It names its target by ROUTE NAME, never by path.

### 2. A report is a card, not a menu entry

An app SHALL NOT declare a menu entry per report, and SHALL NOT declare Reports
as a menu parent with report children. Report PAGES stay routable — deep links,
e2e specs and cards all address them by route name — they simply leave the
navigation, exactly as ADR-110 Decision 1 does for links that leave the app.

Retiring a report's menu entry is declared in `src/menu-layout.json` under
`removals`, like every other placement decision, per ADR-044 Decision 2.

### 3. Reports sits in the footer group

The Reports menu entry SHALL be declared `section: "footer"`, between
`Documentation` and `Features & roadmap`.

The footer group is where the app's about-itself surfaces already live. Reports
belongs with them: it is a place you go deliberately, not a place you work. Put
it there in every app and the operational nav is the same shape everywhere.

### 4. An app with no reports declares no Reports page

The rule is "one page if you have reports", not "a Reports page in all
twenty-one apps". An empty Reports page is a promise the app does not keep, and
ADR-110 Decision 3 already refuses to advertise a surface that is not there.

> **Amended 2026-09-03 by [ADR-114](adr-114-app-chrome-is-seven-items.md).**
> This decision contradicts the title of this ADR, and the title wins. Reports
> is one of the seven chrome items and every app in scope declares one.
>
> The reasoning above stands and the conclusion does not. An empty Reports page
> is still forbidden. What ADR-114 refuses is the inference that an app with
> nothing to report may therefore skip the page: a 2026-09-03 fleet audit found
> **nine apps with no report-like page at all**, and this decision is why that
> was invisible. The gate answered NOT APPLICABLE for every one of them.
>
> Such an app fills the page instead of skipping it.

## Consequences

- **shillinq loses six menu entries** and gains six cards. Its existing
  `ReportingComplianceOverview` keeps its dynamic catalogue; the six view pages
  join it as declared cards.
- **dossiq's Reports parent becomes a footer leaf**, and its report children
  become cards. Its operational nav gets shorter.
- **The gate can only check structure.** It sees that a Reports page is
  `type: reports`, that its entry is in `footer`, and that no OTHER menu entry
  points at a page the Reports page already lists as a card. It cannot see that
  a card's description is accurate or that a report is useful. Those stay
  review judgements.
- **A card pointing at a retired route is a dead end that still looks like a
  report.** The component drops a card naming no route at all, but it cannot
  know that a named route was deleted. gate-53's reachability walk is what
  catches that, and it already runs.
- **Not addressed here:** whether the generated-report catalogues some apps load
  from their own API (shillinq's `/api/reporting/types`) should also become
  declared cards. They are dynamic by nature and stay app-owned for now.

## Related

- [ADR-044](adr-044-menu-architecture.md) — menu architecture, placement is data
- [ADR-110](adr-110-app-navigation-contract.md) — navigation contract
- [ADR-114](adr-114-app-chrome-is-seven-items.md) — **amends** Decision 4; Reports is one of the seven chrome items and every app in scope declares one
- nextcloud-vue#893 — the `reports` page type
