---
name: x-openregister-app-is-load-bearing
description: x-openregister.app in a register descriptor is NOT metadata — with it on the new app id, decidiq's fragment seedData objects never imported and the Goals index rendered empty, twice; reverting that one line turned E2E green
metadata:
  node_type: memory
  type: reference
  hub: hub_blast-radius
  visibility: public
---

`x-openregister.app` in `lib/Settings/<slug>_register.json` looks like
attribution. It is **load-bearing at import time**.

**Measured on decidiq (2026-08-23), controlled experiment, one variable:**
with the field set to the NEW app id, `Goals: index lists all five seeded goals`
failed twice in a row (58.9s, burning the full 45s row timeout). Reverting that
single line to the OLD id — nothing else changed — turned E2E green.

**The failure shape is why it takes hours to find:**
- the `goal` SCHEMA still imported (ci-seed listed it among schemas present)
- the page still MOUNTED (`cn-index-page` assertion passed)
- other fragment-seeded objects still rendered (`facets-decision-detail` reads a
  `toezegging` from fragment 45)
- only the goal OBJECTS never arrived

So it participates in resolving which register a `lib/Settings/register.d/*.json`
fragment's `x-openregister.seedData` is imported into. `SettingsService` calls
`importFromApp(appId: Application::APP_ID, …)`; the descriptor's `app` must
agree with the register the objects belong to, and **the register slug does not
move with the app id**.

🔑 **The attribution moves with the register SLUG, never with the app id.**

**Blast radius is limited to apps that actually use fragment seedData.** Verified
by counting: larpinq 7 fragments, humaniq 31, integriq 43, stackiq 2, dossiq 20,
buildiq 10 — **all with `seedData` count = 0**, so the same change merged into
those apps is inert there. Check before assuming an app is affected:

    grep -l seedData lib/Settings/register.d/*.json | wc -l

⚠️ **Do not pin this field to `Application::APP_ID` in a test.** I "fixed"
decidiq's `RegisterJsonTest` to assert exactly that, reasoning attribution "must
follow the app id". Wrong, and the test would have re-broken it the moment
someone trusted it. Pin the frozen literal with the measurement written beside
it.

Related: [[a-rename-detonates-every-diff-scoped-gate]],
[[what-a-value-rename-must-never-touch]],
[[fleet-iq-renaming]]
