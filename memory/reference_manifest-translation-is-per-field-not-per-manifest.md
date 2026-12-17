---
name: manifest-translation-is-per-field-not-per-manifest
description: nc-vue components translate SOME manifest fields and not others. A half-Dutch screen is not a missing key; it is a field whose component never called cnTranslate. Check the component before adding translations.
metadata:
  node_type: memory
  type: reference
  originSessionId: 5e8919c4-9f99-490f-a288-5ea428c8e4dc
  modified: 2026-08-30T17:36:32.830Z
  hub: hub_patterns-openregister-and-ui
  visibility: public
---

🔴🔥 **"The manifest is translated" is never true of a whole manifest.** Each nc-vue
component decides, field by field, whether to run a manifest string through the injected
`cnTranslate`. A screen that is half Dutch is usually **not** a missing key. It is a field
whose component never asked.

**Measured 2026-08-30, live, on a Dutch zaakafhandelapp account.** The nav read *Zaken*,
*Relaties*, *Documentatie* while the dashboard beside it read *Open cases*, *Persons*,
*Settings* and *0 cases* — and `nl.json` already held `"Open cases": "Openstaande zaken"`
and `"Settings": "Instellingen"`. Same manifest, same catalogue, same page, two outcomes.

The split fell exactly on the field path:

| field | translated? |
|---|---|
| `menu[].label` (CnAppNav) | yes |
| page `title` / `description` (CnDashboardPage `resolvedTitle`) | yes |
| walkthrough `title` / `body` / `task` | yes |
| **`pages[].config.widgets[].title`** | **no** (fixed, nextcloud-vue#863) |
| **`widgets[].props.countLabel`** | **no** (fixed, nextcloud-vue#863) |

🔑 **Diagnostic order when a string renders English.** Do these before writing any
translation, because the first two are far more common than a missing key:

1. Does `l10n/<locale>.js` exist and hold the key? The browser reads the `.js`, not the
   `.json` → [[l10n-runtime-json-and-dynamic-key-blindspot]].
2. Is the key in `nl.json` already? If yes, the catalogue is fine and the **component** is
   the bug. Find where the field is rendered and check for `effectiveTranslate`.
3. Only then add the key.

## Where the line belongs, when fixing one of these

Translate at **display** time, never at storage or config time:

- `getWidgetTitle()` is one chokepoint for all 8 widget branches, so the fix goes there
  rather than at each of the 8 call sites.
- `configWidget()` pre-fills the **config modal** and must stay raw. Translating there
  persists a translated string back into the widget definition on save.
- A user-typed `customTitle` must stay raw. They wrote it in their own words; a catalogue
  miss would be indistinguishable from a hit.

⚠️ **A test for this class must be shown to fail.** 177 existing dashboard tests passed
both before and after the fix — they only proved nothing broke. The 2 new tests that assert
translation fail against the unpatched component; the 6 that assert `customTitle` is *not*
translated pass either way. Stash the fix and re-run, or the suite proves nothing →
[[would-the-instrument-say-the-same-thing-if-it-were-broken]].

## The fleet did NOT need bulk translation work. Measured, 2026-08-30

Restricted to genuinely user-visible manifest fields (`label`, `title`, `description`,
`body`, `task`, `placeholder`, `emptyText`, `heading`, `subtitle`), **all 20 fleet apps
report ZERO manifest strings missing from `nl.json`** — counts ranging from planninq's 5 to
shillinq's 1,413, so the measurement is real and not a vacuous pass.

So the English-in-a-Dutch-UI report was never a translation gap. It was the two mechanical
faults above: four apps shipping no `.js`, and one component not asking.

⚠️ **Including `name` in that field list over-reports badly and the fix would be harmful.**
It first showed 17 "missing" on integriq and 9 on openregister. Those resolved to
`/observability/metrics[].name` — **Prometheus metric identifiers** (`objects_created_total`,
`api_product_errors_total`) — plus register slugs (`DeadLetters`, `CaseShares`), product
names (`Deck`, `OpenConnector`), and zaakafhandelapp strings that are *already Dutch*
(`Besluiten`, `Klanten`). Translating a metric name breaks the metric.

🔑 `name` is used for both display labels and identifiers, so it cannot be treated as a
translatable field by path alone. Same lesson as
[[a-gate-finding-is-a-question-not-an-instruction]]: the list was a question about 17
strings, and the correct answer for most of them was "no".

## A NEW component ships with the same fault unless it is built in (2026-09-01)

`CnReportsPage` (ADR-112) rendered `{{ card.label }}`, `{{ card.description }}`,
the category names and the page description **straight from the manifest**. dossiq
already had every one of those keys in `en.json` AND `nl.json`, and the page still
showed English to Dutch users, because the component never asked.

This is not a legacy defect being cleaned up. It is the DEFAULT state of any new
component that renders manifest data: nothing translates for you.

🔑 **The pattern to copy is `CnAppNav`**: `inject: { cnTranslate: { default: () => (key) => key } }`,
a `translate` prop that overrides it, `effectiveTranslate()`, and a `tr()` helper
applied to every rendered field. Identity default so the component still renders
outside a `CnAppRoot`.
🔑 **Per-field means a partial fix still ships a half-translated screen.** Category
names were the field a cards-only fix would forget.
🔑 The library's OWN chrome (filter labels, empty states) goes through
`t('nextcloud-vue', ...)`, not the app's translator — bare English literals as
defaults are the same bug one layer down.
🔑 A component's built-in fallback and a manifest override need DIFFERENT
translators. Getting that backwards puts app strings in the library domain.
⚠️ The l10n parity checker's `MANIFEST_TEXT_FIELDS` does not include `categories`
(a map of id → display name), so it is **blind to that field** — the checker
green-lit a screen it could not see. Fixed in nextcloud-vue#904.
