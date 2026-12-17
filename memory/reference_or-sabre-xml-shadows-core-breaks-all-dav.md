---
name: or-sabre-xml-shadows-core-breaks-all-dav
description: "openregister vendors sabre/xml 4.1.0 while NC core ships 2.2.11 — its autoloader wins, so Sabre\\DAV\\Xml\\Service fatals and EVERY DAV request 500s, silently breaking Contacts + Mail (Vue apps fail to mount, blank page, no console error in Contacts)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 8567f7d8-76cd-42e0-8782-0a40ca167d08
  modified: 2026-07-27T12:32:29.891Z
  hub: hub_build-deps-e2e
  visibility: public
---

🔥🔥 **openregister's vendored `sabre/xml` breaks ALL DAV on the dev instance** (diagnosed live 2026-07-27; the "fresh-install fatal" first noted in [[or-dead-ci-gates-hid-17-real-bugs-2026-07-26]] is the same root cause, now seen breaking a warm dev instance too).

## Symptom chain (easy to misdiagnose)
- `Contacts` → **blank page**, Vue app never mounts, **0 console errors** (looks like an app/theme bug).
- `Mail` → shell renders but the message list never appears; console shows `_discoverPrincipalUri` → `remote.php/dav/` **500**.
- Any `PROPFIND /remote.php/dav/` → **500**.
- nextcloud.log: `Type of Sabre\DAV\Xml\Service::$elementMap must be array (as in class Sabre\Xml\Service) at /var/www/html/3rdparty/sabre/dav/lib/DAV/Xml/Service.php#14`

## Root cause
- NC core ships **sabre/xml 2.2.11** (`/var/www/html/3rdparty`).
- openregister `composer.json` requires **`sabre/vobject ^4.5`**, which allows `sabre/xml ^2.1 || ^3.0 || ^4.0` → composer resolved **4.1.0** into `custom_apps/openregister/vendor/sabre/xml`.
- openregister's autoloader registers first, so core's `Sabre\DAV\Xml\Service extends Sabre\Xml\Service` inherits the **4.1.0** parent whose `$elementMap` is **typed** → PHP fatal on every DAV request.
- 🔑 openregister's own code never references `Sabre\Xml` directly — it is a pure transitive dep of vobject.

## Fix (composer-level — a directory move is NOT enough)
Constrain openregister to a core-compatible xml: add `"sabre/xml": "^2.2"` to its `require` (vobject 4.5 accepts `^2.1`), then `composer update sabre/xml`.
- ❌ **Do NOT just `mv vendor/sabre/xml` aside** — I tried; the classmap still points there and the 500 merely changes to `include(...XmlDeserializable.php): Failed to open stream`. Restored immediately.
- Verify after: `curl -X PROPFIND -u <user>:<pass> http://localhost:8080/remote.php/dav/` must return **207**, not 500.

## Related environment gotchas seen the same session
- 🔑 **Docker Desktop restarted** → Postgres did a long crash-recovery (`syncing data directory (fsync)`) and every compose stack without `restart:` policies stayed **Exited** (La Suite docs: 13/14 down). While PG recovers, `occ app:list` returns a **TRUNCATED list** — custom_apps appear to have vanished. They have not; wait for `pg_isready` then re-check. Do not "repair" during recovery.
- nldesign per-user theme preview **expires** (`preview_expires_at`); when it lapses the UI silently reverts to the instance theme. Re-set both user-values to renew.

See [[lasuite-parity-and-govt-theming]] for the per-user preview technique used to test themes without touching the shared instance.

## 🔑 2026-07-27 — why the dev instance still had 4.1.0 (investigated properly)
The fix was **already upstream**; the instance simply never received it. Precise topology:
- `apps-extra/openregister` is a **git SUBMODULE**, not a clone — `.git` is a *file* (`gitdir: ../.git/modules/openregister`). ⚠️ `test -d .git` returns false and misleads you into thinking the container serves a non-git copy. It does not: a marker-file probe proved `/var/www/html/custom_apps/openregister` **is** bind-mounted from that submodule.
- Remotes: `origin` = github ConductionNL/openregister, plus a `codeberg` remote. Parent repo pins `f91c11ab`; the checkout sits at **`37411c692` (2026-07-25)** and `git submodule status` flags it `+` (drifted from the pin).
- The `sabre/xml ^2.2` pin landed upstream **2026-07-26** in `f42184dcf` (#2152) — i.e. the instance runs code from **the day before the fix**. Only ~50 commits / 1 day behind, not rotten.
- 🔑 **`vendor/` is gitignored** → a `git pull` alone does NOT fix it; `composer install` must follow to actually replace sabre/xml 4.1.0 with 2.2.11.
- ⚠️ That tree also carries a large uncommitted WIP (43 files, ~1.7k insertions). Confusingly *some* modified files already **match** origin/development — files were copied in rather than pulled — but `composer.json` was NOT among them, which is exactly why the pin is missing.
- **Minimal remedy that avoids the WIP entirely:** `composer require --dev "sabre/xml:^2.2" --update-with-dependencies` inside the submodule — writes the same 2 lines upstream already has and refreshes vendor, touching none of the 43 modified files. Verify with `curl -X PROPFIND -u <u>:<p> localhost:8080/remote.php/dav/` → expect **207**.

## ✅ 2026-07-27 — FIXED and verified on the dev instance
`composer require --dev "sabre/xml:^2.2" --update-with-dependencies` → downgraded **sabre/xml 4.1.0→2.2.11** and **sabre/uri 3.1.0→2.3.4**. Result: `PROPFIND /remote.php/dav/` **500 → 207**, zero new `elementMap` fatals, **Contacts renders (251 contacts)** and **Mail renders** (5 seeded messages). openregister itself unaffected — still enabled, `/apps/openregister` HTTP 200, no vobject errors.

### Running composer against this submodule — the traps, in order
1. Host PHP is **8.2** but openregister requires **^8.3** and there is **no composer in the NC container** → run composer in a container: `docker run --rm -v $PWD:/app -w /app composer:2 …`.
2. `Could not authenticate against github.com` — composer.json has **VCS repositories** (`theodo-group/LLPhant`, codeberg `Conduction/sapp`) needing API auth. Mount the host creds: `-v /home/rubenlinde/.config/composer:/tmp/composer -e COMPOSER_HOME=/tmp/composer`.
3. `ext-gd` / `ext-xsl` missing in the composer image (required by *locked, untouched* packages phpspreadsheet/phpword/phpqa) → add `--ignore-platform-req=ext-gd --ignore-platform-req=ext-xsl`. Safe: only sabre/* is being updated.
4. 🔑 **`vendor/` is owned by `www-data` (33:33)** from a previous in-container install, while source files are `rubenlinde` (1000). Running as uid 1000 → `Permission denied` writing `vendor/composer/tmp-*.zip`. Run composer **as root**, then restore the split ownership: `chown -R 33:33 vendor && chown 1000:1000 composer.json composer.lock`.
5. Composer cleanly reverts composer.json/lock on failure — a failed attempt leaves no mess, but back them up anyway.

### Also learned: a blank NC app page can be a URL problem, not a code problem
`/index.php/apps/contacts` redirected to the **doubled** path `/apps/contacts/index.php/apps/contacts` and rendered blank. The canonical **`/apps/contacts/`** works. Always retry the canonical form before diagnosing an app as broken.
