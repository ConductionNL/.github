---
name: fleet-schema-title-i18n-2026-07-25
description: "Fleet-wide fix: schema property TITLES authored English + translated at display layer via nc-vue cnTranslate; NOT an OR metadata-i18n system"
metadata:
  node_type: memory
  type: project
  originSessionId: 56504b3e-452c-4b64-8fa7-48b424e9f821
  modified: 2026-07-26T19:17:36.900Z
  hub: hub_programmes
  visibility: public
---

Manifest index tables/forms/widgets render **schema property titles verbatim**,
so Dutch-authored titles showed `NAAM · NIVEAU · CATEGORIE` to English users
(docudesk#341, found by the first real e2e run 2026-07-24).

## 🔑 The locked decision (fleet rule)
- Property **names/keys stay English** — never language-specific (API predictability).
- Property **titles authored in English** = canonical source.
- Translation at the **DISPLAY layer** via each app's `t()`, resolved through
  nc-vue's injected **`cnTranslate`** (CnAppRoot provides `this.translate`, bound
  to the host app id; default identity standalone).
- ❌ **NOT** an OpenRegister metadata-i18n system — that approach (a per-language
  `title` map) was specced then **DROPPED** (openregister #2085 → reverted #2092):
  it would make property names language-specific and break API predictability.

## What shipped (2026-07-25, orchestrated: 1 opus nc-vue agent + 7 sonnet app agents)
**nc-vue Phase-1 — MERGED to beta (Codeberg PR #238):** `columnsFromSchema` /
`fieldsFromSchema` / `filtersFromSchema` gained an optional `translate` fn
(pure, identity fallback = byte-identical); 10 components inject `cnTranslate`
and apply it (CnDataTable, CnObjectDataWidget, CnFormDialog, CnAdvancedFormDialog,
CnPropertiesTab, CnSetupWizard, CnFacetSidebar, CnIndexSidebar, CnIndexPage,
CnInfoWidget, CnObjectCard). 🔑 Correctly EXCLUDED **CnSchemaFormDialog** (a
schema EDITOR — translating would corrupt the authored source) and avoided a
**double-translation** trap in CnIndexPage.governedColumns (feeds CnDataTable
which already translates). jest 128 green on the helpers+table.

**7 app title/l10n PRs — ALL merged to development + guard-verified (zero key/enum
drift each):** docudesk #343 (155 titles), shillinq #385 (**254**), softwarecatalog
#406 (158 occ/105 uniq), procest #679 (46), pipelinq #653 (38), openconnector #1060
(24), hermiq #39 (10). ~685 title occurrences total. Each: Dutch title→English,
EN identity + NL value added to l10n (en/nl .json + .js where present), register
info.version + info.xml `<version>` bumped.

## 🔑 Verification pattern that worked (do this for register-title changes)
Diff merge-base vs merged: walk `components.schemas` recursively, assert the
**property-key SET** and **enum SET** are identical (only `title` values changed).
Ran on every app — all NONE. This is the guard that a re-authoring didn't corrupt
the API.

## Gotchas / learnings
- 🔥 My per-app Dutch-title **estimates were WILDLY low** (openconnector est ~1 →
  24; pipelinq ~7 → 38; procest ~4 → 46; shillinq ~39 → 254). Agents did full
  recursive scans — always instruct that, never trust a token-heuristic count.
- 🔥 procest's register is **`procest_register.json`**, NOT `ori_register.json`
  (that one was already English). My file pointer was wrong; agent caught it.
- Left UNTOUCHED across all apps (property-scope only): **schema-LEVEL titles**
  (entity/tab names like `Voorziening`, `Organisatie`) — a follow-up. Also
  auto-generated ArchiMate/GEMMA titles that mirror their key (softwarecatalog) —
  correctly left, translating would invent labels.
- Pre-existing fleet debt surfaced: l10n **.js vs .json twin drift** (docudesk
  en.js 483 vs en.json 743); check-l10n-parity failing on ~34 stale EU locales
  everywhere. Both out of scope, left alone.
- ⚠️ **Parallel agents share the scratchpad dir** — shillinq agent hit a filename
  collision (`all_titles.txt` overwritten by a sibling). Give agents per-app
  unique scratch paths.

## Activation DONE (2026-07-26)
Two nc-vue channels carry the display-layer fix; ALL 7 apps bumped + merged.
- **Vue 2 / beta line:** published **beta.221** (another session reconciled my
  Codeberg PR#238 + a sibling #534 onto canonical beta, then moved publish to
  **GitHub-canonical** via PR#240). Verified the published tarball contains the
  change. Bumped: docudesk#344 (**LIVE-VERIFIED EN headers on 8080** — Templates
  showed `Name·Category·Page format` where it was `NAAM·CATEGORIE·PAGINAFORMAAT`;
  Dutch chrome active; NL resolution proven vs real register+nl.json),
  pipelinq#654, openconnector#1062, softwarecatalog#408, shillinq#391.
- **Vue 3 / vue3 line:** 🔥 the real vue3 branch is **`feat/vue-3`** (2.0.5, has
  CnAppRoot providing cnTranslate) — NOT `origin/main` (a dead 0.1.0-beta.10 with
  no CnAppRoot; first port PR#538 went there, closed). Re-ported to feat/vue-3
  (PR#539), **manually published 2.0.6 to the `vue3` tag** (`npm publish --tag
  vue3 --ignore-scripts`; token=info-conduction), verified tarball+built-dist
  helper RUNS, pushed `v2.0.6` tag via `gh api` (git https push has no cred
  helper). Bumped hermiq#46 + procest#680.
- 🔥 **procest `npm run build` is SABOTAGED by its own `prebuild: vue-demi-switch
  2.7`** → 23 pinia/vue-demi "export not found" errors. Bypass: `vue-demi-switch
  3 vue` then run webpack DIRECT with `npm_package_name/version` + NODE_OPTIONS
  max-old-space (see [[procest-vue3-live-build-recipe-and-cnapproot-compat-crash]]). js/ gitignored on most apps → CI builds; docudesk/others commit js/.
- ⚠️ `npm whoami` 401 was a stale WORKTREE-LOCAL `.npmrc` shadowing ~/.npmrc; rm it.

## Follow-ups CLOSED (2026-07-26)
1. ✅ **Vue3 render smoke-test** — hermiq (Vue 3, cnTranslate build) renders
   dashboard + /agents + /store on 8080 with **0 console errors** = no vue3
   runtime crash. Tables empty (no seed data), so header-translation proven via
   the beta line + runtime nl.js keys, not a populated vue3 table.
2. ✅ **Schema-LEVEL titles → English** (5 apps, 55 titles, all merged +
   guard-verified key/enum/property-title drift NONE): docudesk#345 (2),
   procest#681 (9), pipelinq#655 (2), softwarecatalog#409 (11), shillinq#394 (31).
   🔑 agents scanned register.d/* fragments + all schemas (found far more than my
   5-app estimate). Kept domain proper-nouns untranslated (BRP/BSN/VNG
   Klantinteracties/Kassakoppeling/GEMMA/BIO).
3. ⚠️ **"l10n twin-drift" is actually a LARGE general-l10n gap, NOT a resync.**
   Measured on docudesk: **258 USED literal keys (t('docudesk','...')) missing
   from runtime en.js** (en.json 834 vs en.js 571). The sync script is js→json
   (.js canonical), so running it would DROP the extra json keys — the agent
   rightly refused. My schema-title keys ARE in both .js and .json and translate
   at runtime (verified nl.js: Level→Niveau etc.), so this gap does NOT affect the
   i18n-title work. It is a separate app-wide localization-coverage project (~258
   strings/app to author in nl.js) — do NOT machine-translate blindly. Also
   check-l10n-parity fails on 34 stale non-en/nl locales fleet-wide (pre-existing).

## Still open (separate projects, NOT rushed)
- General l10n coverage: ~258 used strings/app missing from runtime .js (see #3).
- 34 stale EU-locale l10n files fleet-wide.

See a private note, [[ncvue-published-dist-vue-runtime-bug]].
