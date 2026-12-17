# ADR-114: The app chrome is seven items, and one gate says so

## Status

Proposed. Consolidates the placement half of [ADR-044](adr-044-menu-architecture.md), and **amends** [ADR-018](adr-018-features-roadmap-menu.md) (lifts its gate moratorium), [ADR-080](adr-080-store-plane.md) (adds the placement decision it records as absent) and [ADR-112](adr-112-reports-are-one-page.md) (resolves the contradiction between its title and its Decision 4). Keeps [ADR-110](adr-110-app-navigation-contract.md) Decision 4 intact and re-states its exemption test as a measurement.

## Date

2026-09-03

## Context

A user opened two apps side by side and asked why the bottom-left of the navigation was not the same in both. It is not, and until this ADR nothing said it had to be.

Seven things belong at the bottom-left of every Conduction app. Two of them the shell draws by itself: `CnAppNav` auto-prepends **Personal settings** and **Admin settings** into Nextcloud's settings foldout (ADR-079, ADR-110 Decision 2). The other five are declarations in the app's own manifest: **Documentation**, **Store**, **Reports** and **Features & roadmap** in the footer group, and **Flows** in the settings foldout.

### What the fleet actually ships

Measured 2026-09-03 across all 21 core apps, from the **effective** manifest assembled by `scripts/lib/build_effective_manifest.js`, walking `children[]` as well as top-level entries. That last detail is not a footnote. ADR-110's own audit walked only top-level entries, read a nested `Flows` as absent, and published a withdrawn claim about integriq because of it.

| Item | Apps carrying it | Missing from |
|---|---|---|
| Documentation | 17 of 19 | launchpad, humaniq |
| Features & roadmap | 16 of 19 | launchpad, humaniq, planninq |
| Flows | 17 of 19 | zaakafhandelapp, planninq |
| Reports | 3 of 19 | 16 apps |
| Store | 4 of 19 | 15 apps |

**One app out of 21 carries all seven, and it is dossiq.** Placement disagrees on top of that: Store sits in `main` in integriq, buildiq and hermiq and in `footer` in dossiq, and openregister's Reports is nested one level down inside `main`.

Two apps are not in those denominators. thematiq ships `pages: []`, so it renders no manifest-driven UI and has no navigation to be uniform with. versioniq ships no `src/manifest.json` at all.

### Why five ADRs did not produce one chrome

Each item has an ADR. None of them owns the set, and three of them actively prevent the set from being enforced.

- **ADR-112** is titled *"Reports are one page of cards, in the footer, in every app"*. Its Decision 4 says the opposite: the rule is *"one page if you have reports"*, not *"a Reports page in all twenty-one apps"*, because an empty Reports page is a promise the app does not keep. The title and the decision cannot both be followed.
- **ADR-018** says *"Every Conduction app SHALL mount the Features & Roadmap menu entry"*, then closes with *"Hydra's review gates MUST NOT fail apps for missing the menu entry while the ADR is Proposed"*. It has been Proposed since it was written. The mandate has never been enforceable.
- **ADR-080** governs what an app may **call** a Store. It never says an app must have one, and it records no placement decision at all. dossiq's own manifest note flags this: *"openbuild, hermiq and integriq put Store in the main section instead; ADR-080 records no placement decision, so one of the two conventions is wrong."*
- **Documentation** is described, never required. ADR-110 mentions the 18 footer links in its consequences and leaves them where they are.
- **ADR-110 Decision 4** is the one unambiguous mandate in the set, and it has no gate.

### Every menu gate is presence-blind

The gates read shape, never existence. That is why 15 apps can ship without a Store and stay green.

- **gate-60 icon-vocabulary** validates the icon on an entry that exists. Its own comment names *"Dashboard / Store / Settings / Documentation / Features & roadmap"* as **the cross-app chrome**, which is the only place the set is named anywhere, and that list has neither Reports nor Flows in it.
- **gate-62 store-plane** and **gate-63 settings-surface** iterate entries that exist and judge their names.
- **gate-104 reports-one-page** states in its own header that it *"does NOT require an app to HAVE a reports page"*. An app with no reports page is NOT APPLICABLE.
- **gate-53 effective-manifest-crossref** checks that a declared entry resolves to a route. It cannot ask why an entry was never declared.
- **`navigation-budget`**, specified in ADR-097 Decision 8, was never implemented. It is absent from the runner.

The scaffold reinforces the gap. `nextcloud-app-template/src/manifest.json` ships Documentation and Features & roadmap, and nothing else, so a new app starts three items short on its first commit.

## Decision

### 1. The chrome is these seven, in this order, in these sections

| Order | Item | Section | Page type | Declared by |
|---|---|---|---|---|
| 90 | Documentation | `footer` | `href` to the app's docs site | the app |
| 92 | Store | `footer` | `store` | the app |
| 95 | Reports | `footer` | `reports` | the app |
| 100 | Features & roadmap | `footer` | `roadmap` | the app |
| n/a | Flows | `settings` | `flows` | the app |
| n/a | Personal settings | `settings` | shell | `CnAppNav` |
| n/a | Admin settings | `settings` | shell | `CnAppNav` |

An app in scope SHALL carry all five declared items.

**What is fixed is the SEQUENCE, not the numbers.** The footer reads Documentation, then Store, then Reports, then Features & roadmap, in every app. The orders in the table are what a new entry takes.

> **Clarified 2026-09-03.** This first read *"the orders are the ones dossiq already ships and are fixed"*, which is not what the fleet does and not what a user can see. Measured across the 19 manifest-driven apps: openregister runs its footer at 1 and 2, pipelinq at 160 / 200 / 230, keepiq at 80 and 85, and **every one of them is already in the right sequence**. Renumbering them would be a fleet-wide diff that changes not one pixel. gate-107 therefore enforces the relative order, which blocks nothing today and catches the next entry dropped in at the wrong number.

**A page type is not the only correct implementation.** The `type` column is what a new surface should use, and an app that implements one of these as `type: "custom"` at the canonical route path has still met this decision. Two apps do, both deliberately and both saying so in the manifest that ships them: openregister's `/features-roadmap` is custom because *"the built-in roadmap page is not adopted in this shell-swap change"*, and shillinq's reports catalogue is custom because its cards carry a per-card output-format picker and a Generate action `CnReportsPage` cannot express, which gate-104's own header records. What this ADR requires is that the surface exists and the chrome points at it, so gate-107 accepts either the page type or the canonical path.

> This was found by pointing the gate at the live fleet before it merged. A first version tested the page type alone and called openregister's roadmap MISSING, which would have shipped a gate that reds an app for being right.

### 2. The shell draws two of them, and no app declares those two

`CnAppNav` auto-prepends Personal settings and Admin settings. This restates ADR-110 Decision 2 rather than changing it, because the violation is live: shillinq still declares `GeneralSettings` pointing at `/index.php/settings/admin/shillinq`. A hand-rolled copy duplicates the shell's entry and misses its `isAdmin` gating, so it renders for users who cannot use it.

### 3. Reports is mandatory, and ADR-112 Decision 4 is amended

ADR-112's title wins over its Decision 4. Every app in scope SHALL declare one page of `type: "reports"` and one `footer` menu entry pointing at it.

Decision 4's reasoning was sound and its conclusion was wrong. An empty Reports page **is** a promise the app does not keep, so the answer is not to skip the page. The answer is that an app with nothing to report has a gap in its product, and hiding that gap behind a NOT APPLICABLE gate verdict is how it stayed invisible in nine apps.

Nine apps have no report-like page at all: opencatalogi, integriq, filinq, larpinq, zaakafhandelapp, decidiq, buildiq, keepiq and planninq. Each gains a starter set derived from the schemas it already owns, built as real pages and carded into `/reports`. **An empty Reports page is still forbidden.** What changes is that the app must fill it, not that it may skip it.

### 4. Store lives in the footer, and every app has one

ADR-080 gains the placement decision it records as missing: **`section: "footer"`, order 92**. integriq, buildiq and hermiq move. dossiq was right.

ADR-080's Decisions 2, 4 and 5 are untouched. Discovery stays in OpenRegister's `GenericStoreService`, and a surface with no registry configured still renders the app's built-in items and makes no network call. An app that cannot meet Decision 4 does not get to ship a menu entry called Store.

**A Store exemption is measured too, and keepiq is the first one.** An app is out of scope for the Store entry when its OpenRegister register declares zero schemas, because `installable` is the allowlist of schemas an install may write and an empty allowlist refuses everything. Such a surface could carry the word Store and then honour nothing, which Decision 4 above already forbids. keepiq meets that test today: it keeps secrets in its own tables and declares no schemas, so it ships no Store and its e2e asserts the absence rather than leaving it unexplained. The test is `schemas.length === 0` on the app's register seed, re-run per pull request, for the same reason Decision 7 gives: an exemption that names an app instead of stating a measurement goes stale without anyone noticing.

> **Corrected 2026-09-04, when the ratchet promoted Store to blocking and the measurement had to be written down as code.** `schemas.length === 0` on the app's register seed is the wrong test, in both readings, and each reading exempts an app that must not be exempt.
>
> Read as ONE seed file, it measures **zero for shillinq**, which ships 113 schemas across four register files, and zero for larpinq, which ships ten. Read as the schemas the manifest REFERENCES, it measures **zero for openregister**, which references none because it *is* the register app. Measured across all 20 manifest-driven apps:
>
> | test | exempts |
> |---|---|
> | schemas in the first register seed | keepiq, **larpinq**, **shillinq** |
> | schemas across all register seeds | keepiq, **zaakafhandelapp** (ships no seed; consumes 12 schemas defined elsewhere) |
> | schemas referenced by the manifest | keepiq, **openregister** |
>
> No reading isolates keepiq. gate-107 therefore names keepiq in a one-app exemption set rather than measuring, and that is a deliberate narrowing rather than a lapse from Decision 7. The principle there is that an exemption must not go stale unnoticed; a one-app list is checkable by hand in seconds, whereas a measurement that silently excuses shillinq or openregister fails *without* anyone noticing, which is the exact harm Decision 7 exists to prevent. **A wrong measurement is worse than a short list.** If keepiq grows a schema an install could write into, the entry is deleted and the gate fails it like any other app.

**An app declares a store rather than writing one.** ADR-080 Decision 3 kept `install` per app, which would have made this decision cost fifteen backends. It is amended, on Ruben's call: OpenRegister's AppHost hosts the store endpoints and the app declares a `store` block in its manifest, the same offload ADR-040 already does for `/api/health` and `/api/metrics`. The app-specific part is the allowlist of schemas an install may write, which is a list rather than code. The amendment on ADR-080 Decision 3 carries the reasoning, including why this is not a re-run of the cross-app base class that ADR rejected.

### 5. Documentation and Features & roadmap are required, and ADR-018's moratorium is lifted

ADR-018's closing clause forbidding gate enforcement is repealed by this ADR. It was written to protect a fleet that had not adopted the entry yet. Sixteen of nineteen apps carry it now, so the clause protects only the three that do not.

Documentation is an `href` to the app's own docs site. It stays in `footer` and stays always-visible, per ADR-044 Decision 3, and it is not an Integrations entry: it leaves the app, but not for another app.

### 6. Flows keeps ADR-110 Decision 4 unchanged

Flows sits in the settings foldout, built on `CnFlowIndexPage` and `CnFlowDetail`, scoped `app: "<appId>"`. openregister, hermiq and integriq keep theirs in `main` as the three documented placement exceptions.

### 7. The exemption is measured, never listed

An app is out of scope when it renders no manifest-driven UI. The test is mechanical, in this order:

1. no `src/manifest.json` at all, or
2. `pages.length === 0` on the effective manifest.

Today that is versioniq by the first test and thematiq by the second. **planninq is in scope.** ADR-110 named it a Tier-0 adopter when it shipped `pages: []`; it now ships nine pages, so the exemption lapsed and nobody noticed, because the ADR named the app instead of stating the measurement. This is why the test is re-run per pull request and no app is ever named in an exemption list.

### 8. Enforcement is gate-107 `app-chrome`, as a ratchet

A hard gate on all five items would red every app on the day it ships, and a gate that blocks everything gets suppressed. The model is gate-52 `custom-widget-ratchet`.

- Read the **effective** manifest via `build_effective_manifest.js`, so fragments and `menu-layout.json` relocations count as rendered, and walk `children[]`.
- **HARD FAIL from day one:** a missing Documentation, Features & roadmap or Flows entry, any of the five in the wrong `section`, and a hand-rolled `/settings/admin/<appId>` entry.
- **WARN, promoting to HARD FAIL as each rollout lands:** a missing Store or Reports entry. The promotion is a one-line edit per item, and this ADR commits to it.
- **NOT APPLICABLE**, not PASS, for an app out of scope by Decision 7. A gate that reports success for an app it never inspected teaches a fleet sweep nothing.
- **The count is printed on every run, passing or failing.** A gate that is silent when it passes cannot be shown to have run.

### 9. The scaffold ships the whole chrome

`nextcloud-app-template` gains Store, Reports and Flows alongside the two it already has. A new app is born compliant, or the gate reds its first pull request for a gap it inherited.

## Consequences

- **Nine apps gain reports they never had.** That is feature work, not a manifest edit, and it is the honest cost of Decision 3. It is also the finding: those apps ship no reporting at all, and nothing was measuring that.
- **Fifteen apps gain a Store.** Each needs a thin `search()` over an injected `GenericStoreService`, its own `install()`, and built-in fallback items. `install` deliberately does not generalise (ADR-080 Decision 3), so each app's semantics are stated in its page note and reviewed on its own pull request.
- **`type: "store"` is a new shared page type.** dossiq's `StoreGallery.vue` moves into nextcloud-vue as `CnStorePage` rather than being copied fifteen times, per ADR-012.
- **Eleven apps must reach `@conduction/nextcloud-vue` `v2.28.0` first.** `CnReportsPage` landed 2026-08-31 and **v2.28.0 is the first stable release carrying it**; `v2.27.2` does not. Below that, a `type: "reports"` page renders nothing, so shipping the menu entry first would put a dead entry in eleven footers.

  > **Corrected 2026-09-03.** This bullet first read *"Ten apps must move off `^2.24.x`"*. Both numbers were wrong, and from the same mistake: the range was read out of `package.json` while the version that actually ships is the exact one in `package-lock.json`. Every app resolves far above its caret. Measured from the lockfiles: **eleven** apps sit at `2.27.2` (opencatalogi, filinq, stackiq, larpinq, zaakafhandelapp, learniq, portaliq, decidiq, keepiq, hermiq, planninq) and eight are at `2.30.0` or above. It is left visible because the sequencing of the Reports rollout is derived from this number, and because "the caret is not the version" is the shape most likely to recur in the next fleet bump.
- **shillinq loses a menu entry and no capability.** The shell already draws the link it hand-rolled.
- **ADR-097's navigation budget is untouched.** Footer and settings entries are not main-menu entries and never counted against the six.
- **gate-60's chrome list is now wrong** and is corrected to the seven here, so two gates stop disagreeing about what the chrome is.

## Related

- [ADR-044](adr-044-menu-architecture.md) sections and the `menu-layout.json` pipeline this builds on
- [ADR-110](adr-110-app-navigation-contract.md) Flows, Integrations, and the one deep link that stays
- [ADR-112](adr-112-reports-are-one-page.md) **amended** by Decision 3
- [ADR-080](adr-080-store-plane.md) **amended** by Decision 4
- [ADR-018](adr-018-features-roadmap-menu.md) **amended** by Decision 5
- [ADR-079](adr-079-settings-surface-placement.md) the source of the two shell-drawn entries
- [ADR-077](adr-077-semantic-icon-vocabulary.md) the Tier A glyphs these seven use
- [ADR-097](adr-097-navigation-budget.md) the main-menu budget, which this does not touch
- [ADR-040](adr-040-apphost-declarative-observability-and-boilerplate-offload.md) Tier-0 adopters, the source of Decision 7's test
