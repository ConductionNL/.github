---
name: a-schema-fragment-without-a-slug-is-rejected-and-the-reimport-says-success
description: "pipelinq shipped 16 schemas in register.d fragments without a `slug`; openregister rejected each one, imported the other 115, and the app's re-import endpoint answered \"Configuration re-imported successfully\". Nine days dark (2026-09-18 to 09-27)."
metadata:
  node_type: memory
  type: reference
  originSessionId: 71ab8471-3af3-4257-b208-8da5a25bf4a5
  modified: 2026-09-27T13:37:25.943Z
  hub: or-gotchas
  visibility: public
---

# A schema fragment without a `slug` is rejected, and the app's re-import says success

**What happened (2026-09-27, pipelinq).** Four `lib/Settings/register.d/*.json` fragments
(party kinds, party fields and indicators, customer satisfaction, programme portfolio)
declared 16 schemas with no `slug`. openregister's `ImportHandler::importSchema()` has
required a non-empty slug since 2026-08-16 (a missing one used to `TypeError` the whole
import), so it threw, `importFromJson()` caught it, listed it under `failed.schemas`,
and imported the other 115. pipelinq's `SettingsController::reimport()` returned
`count($result['schemas'])` and `success: true`. The Settings page showed green. The
party panel, surveys and programme portfolio had no schema on any instance for nine
days, and 13 of the 16 slugs were also missing from `SettingsLoadService::SCHEMA_SLUGS`,
so their `<slug>_schema` config keys would never have been written even after import.

**The instruments that lied.**
- The re-import response counted arrivals, not rejections. "115 schemas imported" reads
  as success unless you know the payload declares 131.
- The 33 OTHER slug-less entries were harmless: they override a schema the monolith
  names with a slug, and the deep merge keeps the base slug. Only a schema whose EVERY
  definition lacks a slug is rejected. Counting slug-less entries per file (49) says
  nothing; the merged payload (16) is the number.
- `occ config:list pipelinq` showed 77 `_schema` keys, so "the install writes schema
  keys" looked true. The 13 missing ones were absent, not wrong.

**How to check, in order.**
1. `tail nextcloud.log | grep "PARTIAL IMPORT"`: openregister names every rejected slug
   in one warning line per import.
2. Merge the fragments the way `ConfigFileLoaderService` does (assoc recursive, lists
   replaced except the additive paths) and list `components.schemas` entries with no
   `slug`. Compare against `oc_openregister_schemas` for the app.
3. Diff the `<slug>_schema` keys `lib/` READS against the keys `SCHEMA_SLUGS` +
   `SCHEMA_CONFIG_KEYS` WRITE. On pipelinq that gap was 51 keys; 13 were this bug, the
   other 38 are inherited debt (marketing, forecast, BRP, messaging services).

**Fixes shipped.** pipelinq: `slug` on all 49 entries, 13 slugs added to `SCHEMA_SLUGS`,
`reimport()` returns `success: false` and names the rejected slugs, tests
`RegisterFragmentSlugTest` (every entry slug === key; merged payload has no slug-less
schema; the 16 are in SCHEMA_SLUGS). openregister: Pass 1 defaults a MISSING slug to
the component key, as it already did for `title`; a present-but-blank slug is still
rejected (`ImportHandlerSlugDefaultsToKeyTest`).

**Related.** [[an-app-that-leads-openregister-on-dexie-goes-dark]] (the same app, the
same day, a different silent failure), [[a-guard-with-a-full-test-suite-and-no-call-site]],
[[the-instrument-answers-about-something-adjacent]]. pipelinq#2036 was the earlier
instance of "slug not in SCHEMA_SLUGS, key never written".

## Sequel, same day: the platform's own catalogue verb fails the platform's own import

Once the re-import reported rejections, the next run (against openregister 2.1.33)
refused pipelinq's `lead` and `enquiry`: `Invalid authorization action 'export'`.
Neither fragment names `export`; no fleet fragment does. The **stored** rows carry it,
written by openregister's permission matrix from `PermissionCatalogue::CANONICAL`
(nine verbs), while `Schema::validateAuthorizationRules()` accepted only the four
CRUD verbs plus declared actions. ~280 schemas of 17 apps on the dev instance carry
`export`; every one of them would fail its app's next import. Fix (openregister
`fix/catalogue-verbs-are-valid-authorization-actions`): read `array_keys(CANONICAL)`,
the same shape as the 09-19 control-key fix. 🔑 when an import rejects an action the
fragment does not contain, look at the STORED row: the merge is what gets validated.

## Instrument that lied here: the settings endpoint returns a WHITELIST

`GET /api/settings` (and the `config` in the re-import response) returns only the
keys `SettingsService` whitelists. Reading `campaign_schema` off it said "(unset)"
while `occ config:app:get pipelinq campaign_schema` said 1263. A whitelisted key
(`timeEntry_schema`) landing in the same response is what made the wrong reading
look right. 🔑 verify app config with `occ config:app:get`, never through an
endpoint that chooses what to show.

## Sweep and rename that followed (2026-09-27)

pipelinq #2064: 30 more slugs into `SCHEMA_SLUGS`, three key mappings
(`billingTimeEntry`→`timeEntry_schema`, `channelConversation`→`conversation_schema`,
`channelMessage`→`message_schema`), and `SchemaConfigKeysAreWrittenTest`, a ratchet
that fails on any `<slug>_schema` literal in `lib/` the install does not write unless
allowlisted with a reason (10 are). `survey`/`surveyInvitation` renamed to
`satisfactionSurvey`/`satisfactionSurveyInvitation` (openregister owns the bare
slugs); keys kept; rows renamed by `RenameCollidingSchemaSlugs`; old zero-object rows
pruned with `occ openregister:schemas:prune-retired --app pipelinq --slug … --apply`.

- 2026-10-11 harvest (session 996cca68): two more rejection causes with the same silent outcome (`PARTIAL IMPORT` in the log, the upgraded instance keeps the OLD schema): (1) an unknown key in an `x-openregister-extends-form` map ("Invalid x-openregister-extends-form declaration: 'hideOnCreate'"; openregister#4585 now accepts form roles via `ExtendingFormDeclaration::FORM_ROLES` and still refuses other unknown keys); (2) an `inputControl` outside the list-filter set text, select, multiselect, range, date-range, boolean (dossiq shipped `textarea`; `inputControl` only drives list filters, a textarea already renders from `maxLength`). Guard pattern from dossiq#3744: snapshot OpenRegister's vocabulary endpoints into `tests/schemas/openregister-accepted-vocabulary.json` and have `ShippedDeclarationsOpenRegisterAcceptsTest` check every shipped key, `inputControl`/`matchType` value and extends-form role against it; refresh the snapshot from a running instance when OpenRegister's vocabulary changes. Live proof after a fix: `POST /apps/<app>/api/settings/load` must return `failed.schemas: []` and the log must have 0 new `PARTIAL IMPORT` lines.
