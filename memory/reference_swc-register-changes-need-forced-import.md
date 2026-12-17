---
name: swc-register-changes-need-forced-import
description: occ upgrade does NOT apply softwarecatalog register schema changes — new schemas/fields ship dead to existing installs; only a FORCED import applies them
metadata:
  node_type: memory
  type: reference
  originSessionId: ab58fbf8-f5c5-4558-b5a1-288fb89e3b64
  modified: 2026-07-25T07:30:28.889Z
  hub: or-gotchas
  visibility: public
---

🔥🔥 **Shipping a schema change in `lib/Settings/softwarecatalogus_register.json` does NOT
get it onto an existing instance.** Verified live 2026-07-24 (NC 34, softwarecatalog).

Deployed the `development` head, bumped `appinfo/info.xml` 0.2.17→0.2.18, ran `occ upgrade`.
Upgrade reported **success** and ran `InitializeSettings`. Yet in OpenRegister:
- `bioMaatregel` / `sbomComponent` schemas — **not created**
- `module` — missing all 7 new props (`bbnLevel`, `dpiaStatus`, `dpiaDate`,
  `dpiaVolgendeBeoordeling`, `dpiaDocumentRef`, `verwerkingsregisterRef`, `eolProductSlug`)
- `gebruik` — missing all 3 TIME fields

⇒ Eight freshly-merged features were **dead on an upgraded instance while green in CI**.

**What actually applies it** (via an authenticated session, `settings#manualImport`):
```js
fetch('/index.php/apps/softwarecatalog/api/settings/import', {
  method:'POST', headers:{requesttoken: OC.requestToken, 'Content-Type':'application/json'},
  body: JSON.stringify({force: true})
})
```
→ schemas created, magic tables (`oc_openregister_table_<reg>_<schemaId>`) auto-created, props present.

## Why
`SettingsService::loadSettings()` gates `ConfigurationService::importFromApp()` on the register
JSON's **own `info.version`** (+ an md5 signature of `Settings/register.d/*.json` fragments),
**not** the app version. Bumping `info.xml` alone changes nothing. Even with differing versions
(JSON `2.4.0` vs stored `2.3.1+frag.9003c029`) the automatic path applied nothing and logged no
import line — suspect the **three duplicate `Software Catalog Register` rows** in
`oc_openregister_configurations` (ids 7, 117 @ `2.3.1+frag`, 81 @ `2.3.0`) confuse the gate.

## Rules
- After any register-JSON change, **force-import and then verify the schema in the DB** — never
  assume `occ upgrade` did it. Verify with:
  `docker exec conduction-postgres psql -U oc_admin -d nextcloud -tAc "SELECT id,slug FROM oc_openregister_schemas WHERE slug='<new>'"`
- Bump the register JSON's `info.version` in every change that edits schemas (necessary, not sufficient).
- Filed as softwarecatalog#391 (fix the gate + dedupe config rows + post-upgrade assertion).

## ✅ FIXED 2026-07-24 — but it took TWO fixes, and the second only surfaced live
- **sc#396** — fold an md5 of the **monolith's own content** into the computed version (`+base.<md5-8>`),
  and remove a second bug: `shouldLoadSettings()` compared the app's **semver** against the register's
  **content** version (`version_compare("0.2.17","2.3.1+frag…")` → false), which could permanently
  block `loadSettings()` from ever running again.
- **sc#400** — #396 alone was **necessary but not sufficient**. A normal `occ upgrade` then *advanced
  the stored version* while the schema stayed stale, because **`importFromApp(force:false)` does not
  apply changes to EXISTING schemas** (upstream: **openregister#2075**). That is worse than a no-op:
  the instance looks current AND the now-matching version gates off every later import. Fix = force the
  import whenever our own computed signature differs from the stored one.

**Proof recipe (use this, don't trust the suite):** add a throwaway property to a `register.d/*.json`
fragment → hit the **non-forced** path (`GET /api/settings/load`) → confirm it appears in the DB →
remove it → confirm the schema AND stored version revert exactly.
```bash
docker exec conduction-postgres psql -U oc_admin -d nextcloud -tAc \
  "SELECT properties::text FROM oc_openregister_schemas WHERE slug='<schema>'"
docker exec conduction-postgres psql -U oc_admin -d nextcloud -tAc \
  "SELECT id,version FROM oc_openregister_configurations WHERE title ILIKE '%<app>%'"
```
⚠️ `oc_openregister_schemas` has **no `register` column** (a SELECT naming it errors to empty output and
looks like "no rows"), and `authorization` is a reserved word — quote it: `SELECT "authorization" …`.
⚠️ `occ maintenance:repair` does NOT re-enter `loadSettings()` — the repair step early-returns unless the
app **semver** changed. Use the load endpoint or an actual version bump + `occ upgrade`.

## 🔥🔥 FLEET-WIDE: schema property additions never reached magic-table COLUMNS (fixed or#2096, 07-24)
Three stacked bugs meant a property added to an EXISTING schema silently persisted NOTHING:
1. **importFromApp gated schema updates on the schema `version` field** — apps add a property via a
   `register.d` fragment WITHOUT bumping that version ⇒ update skipped, while the *config* content
   version advances separately (looks imported, schema stale). Fixed: apply the update when
   `properties/required/authorization` content differs, regardless of version (or#2075).
2. **`ADD COLUMN … NOT NULL` without a DEFAULT fails on a POPULATED table** (`column contains null
   values`) ⇒ required properties could never be retrofitted. Fixed: add nullable unless a DEFAULT
   backfills (required-ness is validated at write time, not the column).
3. Import only ensured tables for auto-created registers / seed-bearing schemas (or#2086).

**Scale (measured live):** `occ openregister:tables:reconcile --apply` created **10,203 missing
columns across 316 register→schema pairs** — hrmq/shillinq/scholiq/decidesk/softwarecatalog all
affected (e.g. `organisatie` had no `sbomComponents/mergedInto/publicatiedatum` columns). New occ
command ships in or#2096: dry-run reports drift, `--apply` heals it, `--register=<id>` scopes it.
🔑 **It is register-driven** — orphaned tables from REASSIGNED schema ids (e.g. table `13_41` held
softwarecatalog's old Contract cols while schema 41 now means shillinq's Contract, and register 13
no longer declares 41) are correctly left alone. A naive table-name→schema-id scan mis-attributes
these; trust the register's declared `schemas[]`. Sweep sanity: use OR's exact `sanitizeColumnName`
(`preg_replace('/([a-z0-9])([A-Z])/','$1_$2')` → lower → non-alnum→`_`), NOT naive snake (hyphens
`ggm-bron`→`ggm_bron` are false positives).

## 🔥 Duplicate app CONFIGURATION rows from cross-org imports (fixed or#2100)
`ConfigurationMapper::findByApp()`/`findBySourceUrl()` **org-filtered** the import find-or-create,
but an app's config row is a GLOBAL platform record. Importing under a different active org than the
row's owning org couldn't find it ⇒ **inserted a new row every time**. Frequent importers piled up
thousands: **docudesk 4,238**, softwarecatalog 3; 17 apps, **4,333 rows total → 39 after dedupe**.
Same class as or#2089 (tenant filter emptying cross-org registers). Fix = opt-in `$systemLookup`
flag bypassing the org filter, used by the import call sites. Remediation:
`occ openregister:configurations:dedupe` (keep newest per app). 🔑 Mechanism proof: revert the fix →
docudesk re-duplicates on its very next import. The three duplicate softwarecatalog rows I saw during
the #2075 probe were THIS bug (one per org context I imported under).

🔑 Still prefer **fragments over the monolith** (ADR-037) — see
[[woo-orphaned-capability-and-resolve-sentinel-drift]]. And note `deepMergeConfig()`
**concatenates** list values, so a fragment cannot override a base `authorization` list without the
replace-fix shipped in sc#399.

Same family as [[orphaned-capability-defect-class]] — spec-says-done ≠ feature runs.
See also [[or-app-register-config-and-magic-tables]], [[or-register-import-via-repair-step]].
