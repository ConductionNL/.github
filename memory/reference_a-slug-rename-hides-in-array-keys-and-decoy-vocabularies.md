---
name: a-slug-rename-hides-in-array-keys-and-decoy-vocabularies
description: "Fifteen schema-slug renames in one night; the sites that escaped were local array keys spelled like the slug, and words like contract that are also a GDPR lawful basis."
metadata:
  node_type: memory
  type: reference
  originSessionId: 5590796c-35dc-42c0-b6bc-28ed3af4e28f
  modified: 2026-09-05T19:57:23.042Z
  hub: hub_blast-radius
  visibility: public
---

Fifteen cross-app slug renames on 2026-09-05. The per-site triage that worked:
grep every quoted occurrence, classify each as slug or decoy, change by line
anchor or an unambiguous pattern, **never by blanket replace**, then run the
whole app suite.

## Decoys, in rough order of danger

The word is rarely only a slug. Real examples that must NOT move:

- **`contract` is a GDPR Article 6 lawful basis.** Three register fragments and
  `ComplianceService::LAWFUL_BASIS_ALLOWED`. A blanket rename rewrites what a
  consent record claims its legal ground is.
- **ZGW NRC notification fields.** `$notification['resource']` names a ZGW
  resource TYPE. A blanket pass over `tests/` rewrote the NRC fixtures.
- **Log-context keys.** `['booking' => $bookingId]`, ~20 of them in one app.
- **Template context bags.** `$context['service']['name']`.
- **DI container keys.** `$context['service']->find(...)`.
- **Type vocabularies**: activity types, notification `objectType`, product
  types, complaint categories, work-queue `itemType`, row `type` labels.
- **Sibling slugs.** `messageTemplate` and `messageSendBudget` are not claimed
  by anyone; a prefix match takes both.

⚠️ **Three times the suite caught a decoy the reading missed**, and once the
reverse: stackiq's `SELF_ORGANISATION_RELATION_TYPES` looked like relation types
and its entries were passed as `objectType`, so they WERE slugs. Judge by USE,
not by the constant's name.

## The sites a grep cannot find

🔑 **Local arrays keyed by something spelled like the slug.**
`KpiAggregationService::ids()` and `DemoCaseloadGateway::schemaIds()` each build
`['task' => $config]` and pass `$ids['task']` around. Renaming the READERS and
not the BUILDERS made `$ids['caseTask']` null, surfacing as a `TypeError` three
frames away in a class that never mentions the slug. PHPStan then caught the
declared array shapes still saying `task: string`.

The array key is not the slug — it is just spelled like it, so no slug-shaped
triage lists it. **Run the suite even when the grep looks clean.**

## Per app, check before assuming

- Does the register list schemas by SLUG or by descriptor KEY? buildiq lists by
  slug (all 15) and `$ref`s by key; shillinq and humaniq have key == slug
  everywhere. Getting it wrong drops the schema from the register silently.
- `$ref: "#/components/schemas/<slug>"` — stackiq had ten, and a missed one
  points at a schema that no longer exists.
- `tests/e2e/ci-seed.sh` names required slugs, is checked after the import, and
  **exits before Playwright** — a miss reports every spec as NOT RUN.
- Pin the old app-config key (`SCHEMA_CONFIG_KEYS`, `LEGACY_SCHEMA_KEY`). It is
  live persisted state. stackiq's default `<type>_schema` rule silently resolved
  nothing until the pin was added, and only on the REGISTER half.

## Where the rename belongs

Keep cross-app collisions in their own repair step, separate from the
Dutch-to-English vocabulary pass. Two apps created collisions with that pass
(`Mandaat`→`Mandate`, `dienst`→`service`) because it never checked the
destination. stackiq's own planner forbids two sources targeting one name, so
the Dutch pass runs first and the colliding pass moves it afterwards.

See [[a-shared-identity-key-decides-consolidate-vs-namespace]] for which way to
go, and [[running-a-subdirectory-is-not-running-the-suite]] for why the whole suite.

## The deployed BUNDLE must move with the backend

A slug rename touches `src/` — the manifest, `objectTypes.js`, every
`objectStore.fetchCollection('<slug>')`. So deploying `lib/` and `appinfo/`
without rebuilding and deploying `js/` leaves the app asking for the OLD slug
against a database that now holds the new one.

Measured 2026-09-05: after `occ maintenance:repair` renamed stackiq's schemas
correctly, its suite went 100/5 → 98/7 and all three new failures were on
`contract` and `services`, the two renamed slugs. The deployed bundle still
contained `"schema":"contract"`. Nothing was wrong with the code.

🔑 **After a rename, redeploy in this order and verify the last step:**
`lib/` + `appinfo/` → `occ maintenance:repair` (renames fire) → `occ upgrade`
(imports run) → `npm run build` → deploy `js/` → re-seed → run.

🔑 **Verify the bundle, not the deploy command's exit code:**
`docker exec <c> grep -c '<newSlug>' /var/www/html/custom_apps/<app>/js/<app>-main.js`

⚠️ Same family as the rig having no `js/` at all, which made humaniq's whole
frontend dark earlier the same night — see
[[a-borrowed-node-modules-fabricates-a-defect]]. Both times the app was fine and
the deploy was not.
