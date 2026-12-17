# ADR-057: i18n Locale Parity and Key Hygiene

## Status
Proposed

## Date
2026-07-07

## Context

The 2026-07-07 four-dimension fleet sweep found i18n to be the single most
widespread defect class — present, in some form, in nearly every app with a
`l10n/` directory. Two root problems, both mechanical:

**1. Locale checkers validate source completeness, not target parity.** Every
app's l10n check (`check-l10n.js` / `test:l10n`) confirms that keys *used in
code* exist in `en.json`. None of them (by default) checks that `en.json` keys
exist in `nl.json` and the other locales. So Dutch coverage silently rots and
users on the `nl` locale get English-as-Dutch fallback with a green CI. Measured
gaps at HEAD:
- docudesk `nl.json` missing **384 of 682** keys (56%)
- procest missing **322 of 2631**
- openbuild missing **136 of 889** (its own `check-l10n-parity.js` catches this but is **not wired into CI**)
- hermiq `nl.json` has 32 keys, **all leftover template scaffold** — 93% of the product is English-only for Dutch users
- hrmq ships **no `l10n/` directory at all** while `info.xml` claims bilingual support
- decidesk `nl.json` missing 29, other locales 275+ (its `check-l10n-parity.js` exists but is **never invoked**)
- nldesign missing 3 of 94

Notably, decidesk and openbuild both carry a fully-built
`check-l10n-parity.js` that nobody wired into CI — the same dead safety net,
copied across apps.

**2. Dutch prose used as the `t()` key.** ADR-007 already forbids this (keys
MUST be English source), but it recurs unchecked: pipelinq (19 files), procest
(~40 keys, e.g. `t('procest','Aanbestedingen')`), docudesk (6, `'Grondslagen'`),
hrmq (manifest labels `"Uren"`/`"Urenregistratie"` as `translate()` keys). These
render as raw Dutch even in the English locale because `en.json` maps the Dutch
string to itself.

A third, related gap: parity tooling only inspects strings already wrapped in
`t()`. softwarecatalog passes its parity check yet has **31 `.vue` files >50
lines with zero `t()` calls** (ViewObject.vue 4188 lines, ArchiMateImportExport
1889 lines) — large surfaces of user-visible English that are simply never
translatable.

## Decision

### 1. Locale parity is a CI gate
Every app shipping >1 locale MUST run a parity check that fails when any
non-`en` locale is missing a key present in `en.json` (empty string counts as
missing). The check is diff-scoped per ADR-020 at the key level: a PR that adds
an `en` key without its `nl` value fails; pre-existing debt in untouched keys
does not block unrelated PRs (but is reported).

### 2. Wire the existing tooling; standardize it
Apps that already ship `check-l10n-parity.js` MUST wire it into their CI
workflow. The canonical parity checker lives once in the shared tooling (hydra
scripts or `@nextcloud/…`), not hand-copied per app, so it can't silently drift
or sit unwired.

### 3. Dutch-as-key is a hard fail (enforces ADR-007)
A mechanical gate greps `t('<app>', '...')` / `n(...)` / manifest
`label`/`title` values for common Dutch tokens (a curated stopword list:
`en/de/het/van/voor/met/niet/…` plus known offenders) and fails on a match.
The English source string is the key.

### 4. Unwrapped-prose budget
The parity gate is complemented by a high-recall unwrapped-prose scan
(opencatalogi's `find-unwrapped.js` is the reference implementation). New
`.vue`/`.jsx` files above a size threshold with zero `t()` calls are flagged for
review (warn, not block, given false-positive rate).

### Enforcement
- New hydra gate `l10n-locale-parity` (en→all-locales key diff, diff-scoped).
- New hydra gate `i18n-dutch-key` (Dutch-token grep on `t()`/`n()`/manifest labels).
- Both wired into `run-hydra-gates.sh`; the parity checker is shared, not per-app.

## Consequences

- Per-app remediation changes already written this sweep: docudesk
  `docudesk-nl-locale-parity`, procest `nl-locale-coverage-gap-and-dutch-keys`,
  openbuild `openbuild-nl-locale-parity`, hermiq `nl-locale-completeness`, hrmq
  `hrmq-i18n-locale-completeness`, nldesign `l10n-locale-completeness-check`,
  pipelinq `i18n-key-hygiene-dutch-literals`, decidesk `l10n-parity-ci-gate`,
  scholiq `wire-l10n-parity-ci-gate`, planix `fix-l10n-parity-gate`, launchpad
  `fix-l10n-domain-mismatch-mydash-calls`, softwarecatalog
  `i18n-wrap-hardcoded-object-modal-strings`, openconnector (rule-editor literals),
  zaakafhandelapp `wrap-untranslated-detail-view-prose`.
- The gate turns a silent, fleet-wide quality rot into a blocking, diff-scoped
  signal. Translation *content* still needs humans; the gate only guarantees no
  new gap ships unnoticed.
- opencatalogi (dedicated l10n scripting) and larpingapp/shillinq/openconnector
  (already at parity) show the target state is achievable.
