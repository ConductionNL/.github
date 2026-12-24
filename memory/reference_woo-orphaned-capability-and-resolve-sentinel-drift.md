---
name: woo-orphaned-capability-and-resolve-sentinel-drift
description: "OpenCatalogi /woo was green-but-dead because the whole WOO capability was orphaned (no schemas, no config keys, unbacked @resolve sentinels) — fixed oc#766 + a parity test that makes the drift class a build failure"
metadata:
  node_type: memory
  type: reference
  originSessionId: d6df20e9-3327-4925-a5a8-43ba620899f1
  modified: 2026-07-24T11:27:01.395Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

# `@resolve:` sentinel drift = a silent 404 defect class (opencatalogi, fixed 2026-07-23)

**Symptom:** `/woo` rendered "No items found"; console showed
`GET /apps/openregister/api/objects/@resolve:woo_register/@resolve:woo_batch_schema → 404`
— the *literal sentinel string* reached the network as a register id.

**Root cause was NOT the UI.** The entire WOO transparency capability was
**orphaned** — `WooService` (993 L) + `WooController` + 2 Vue views shipped and
`openspec/specs/woo-transparency` said done, but three coupled defects meant it
could never run (`createBatch()` threw `'unconfigured'` on the first call):

1. **No storage schemas.** `lib/Settings/publication_register.json` had 10 schemas;
   `wooBatch` / `wooAssessment` existed nowhere in the repo.
2. **No auto-configuration.** `SettingsService::updateObjectTypeConfiguration()`
   sets `{slug}_register`/`{slug}_schema` for slug-matching types **plus an explicit
   `$ooapiTypeMap`** for prefix-mismatched keys. The WOO keys matched neither
   (prefix `woo_`, slugs `wooBatch`/`wooAssessment`, and `woo_register` is a
   *register* key with no schema slug) → nothing ever set them.
   `occ config:list opencatalogi` confirmed all three absent.
3. **Sentinels never resolved.** `ProvideManifestConfigStateListener::MANIFEST_CONFIG_KEYS`
   omitted them, so `resolveManifestSentinelsSync()` in `src/main.js` left them
   literal *by design* ("unknown / unset keys are left untouched").

## The mechanism to remember
`src/manifest.json` uses `@resolve:<config_key>` sentinels for register/schema ids.
`src/main.js` substitutes them **synchronously before first paint** from
`loadState('opencatalogi', key)`, which is provided by
`ProvideManifestConfigStateListener` from a **hand-maintained key list**. Any
sentinel whose key is missing from that list silently ships to the network and
404s. The listener's docblock literally claimed the list was "kept in sync" — it
had drifted anyway, and the only symptom was a console 404 nobody reads.

🔑 **The durable fix is the parity test, not the three added keys.**
`tests/Unit/Listener/ManifestSentinelParityTest.php` scans the *effective* manifest
(`src/manifest.json` + `src/manifest.d/*.json` + `menu-layout.json`) for
`@resolve:([a-z][a-z0-9_-]*)` and asserts every key is in `MANIFEST_CONFIG_KEYS`,
read via **reflection** (never a duplicated literal list). Mutation-proven in both
directions. Same anti-rot pattern as the `openapi.json` route↔doc parity test
a private note.

## 🔥🔥 THE SEQUEL: the fix itself couldn't provision (ADR-037 monolith trap)
Live-verifying oc#766 on 8080 caught that **the fix had the same disease it cured**.
**PROVEN END-TO-END 07-24**: after oc#768 the marker auto-advanced
`0.7.54+frag.e5843313` → `+frag.8d766918` with `force:false` and **zero manual
intervention**, and `/woo` renders (schema `5028` fetched by real id, 0 new console errors).
The builder added `wooBatch`/`wooAssessment` to the **monolithic**
`lib/Settings/publication_register.json`. But OR's `importFromApp` is
**version-gated**, and `SettingsService::loadSettings()` folds ONLY the
`register.d/` fragment hash into the version:

```
$fragmentSig .= basename($f).':'.md5($content).';';   // per sorted fragment
$currentAppVersion .= '+frag.'.substr(md5($fragmentSig), 0, 8);
```

⇒ **editing the monolith changes NOTHING in the import version** ⇒ gate stays shut
⇒ schemas never import on an existing install. `occ maintenance:repair` ran clean
and provisioned **nothing**; only deleting `imported_config_<app>_version`
(appconfig on **openregister**) forced it. Fixed in oc#768 by moving both schemas
into `lib/Settings/register.d/fix-woo-capability-provisioning.json` — which
`register.d/README.md` mandates anyway. Verified: monolith+fragment deep-merge
reproduces the original byte-for-byte, and the sig goes `e5843313`→`8d766918`
(the *before* value recomputed offline **exactly matched** what the instance had
recorded, confirming the formula model).

🔑 **Rule: any change adding schemas to a Conduction app MUST ship them as a
`register.d/*.json` fragment, never in the monolith** — otherwise it is
green-but-dead on every already-installed instance. A monolith-only register edit
is a silent no-op. Guard shipped: `tests/Unit/Settings/WooRegisterSchemasTest.php`
asserts the schemas are ABSENT from the monolith, plus checks the *effective*
(merged) register against `WooService`'s field inventory — the WOO-PROV-001
acceptance criterion the original build skipped.

## 🔧 Live-verify recipe for the SHARED 8080 instance (worked 07-24)
1. Preserve every dirty shared checkout FIRST: `git checkout -b wip/preserve-<app>-<date>`,
   `git add -A && git commit`, **push it**, and also push the branch tip it sat on.
   Then `git checkout development` — nothing is lost, others recover via the branch.
2. `js/` is **gitignored** (build output) → a branch switch does NOT restale it; if the
   sentinel + substitution logic predate the last build, **no npm rebuild is needed**.
3. `apachectl -k graceful` in the container to drop opcache after switching PHP.
4. 🔥 **`occ maintenance:repair` is killed by SIGHUP** when launched from a tool-call shell
   (even with `nohup`), silently truncating mid-run (EXIT=129) — a truncated log can make a
   broken fix look fine OR a good fix look broken. Use `docker exec -d` so it survives:
   `docker exec -d -u www-data nextcloud bash -c 'php occ maintenance:repair > /tmp/r.log 2>&1'`.
   ⚠️ It enables **maintenance mode** → every HTTP call 503s while it runs.
5. ⚡ Far faster gate test than a full repair: `GET /apps/opencatalogi/api/settings/load`
   calls `loadSettings()` with `force` defaulting to **false** — the exact version-gated path.
   curl+basic-auth hits the login page (CSRF); call it from an authenticated **browser**
   session via `browser_evaluate` + `fetch` with `OC.requestToken`.
6. Restore with `git checkout <preserve-branch>` → `git reset --soft <orig-tip>` →
   `git checkout <orig-branch>` → `git reset` (mixed) to put files back UNSTAGED.

## ⚠️ opencatalogi is BIND-MOUNTED from the shared host checkout
`docker inspect nextcloud` → `apps-extra/opencatalogi => /var/www/html/custom_apps/opencatalogi`
(direct). So `docker cp` writes **through into the shared working tree** (which
routinely carries other agents' uncommitted work and sits on a non-development
branch) — cf. [[no-deploy-to-shared-dev-instance]]. On 07-24 the user
explicitly chose 8080 anyway; it was done SAFELY by preserving both agents' dirty
checkouts to pushed `wip/preserve-*` branches first (recipe above), then restoring
openregister exactly (branch + unstaged/untracked split) afterwards. opencatalogi
was intentionally LEFT on `development` so 8080 keeps serving the fix.
🔑 **The static chain check passed while the feature was still un-provisionable** —
slugs ↔ SettingsService map ↔ sentinels ↔ provided keys all lined up, yet nothing
imported. Static verification cannot see a version gate. Only the live run found it.
Alternative isolated route if the shared instance is off-limits: fed1/fed2
(`/home/rubenlinde/oc-federation-test/`, `docker-compose.federation.yml`).

## 🔥 OpenSpec validator gotcha (cost me two round-trips)
A requirement body containing **angle brackets** (`@resolve:<key>`) makes the strict
validator report *"must contain SHALL or MUST"* even though MUST is present. Remove
the angle brackets (or avoid `<...>` in requirement prose). Cf.
[[openspec-requirement-header-form]].

Shipped: oc#765 (spec) → #766 (impl) → #767 (archive + canonical WOO-PROV-001..003).
