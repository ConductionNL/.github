---
name: or-vendor-sabre-shadows-core-caldav
description: "OpenRegister's include_once vendor/autoload.php (Application.php:356) loads its bundled sabre/xml 4.1.0 which shadows core's 2.2.11 → PHP fatal in all CalDAV (user_status/calendar 500 instance-wide). Durable fix = pin sabre/xml ^2.2 in OR composer."
metadata:
  node_type: memory
  type: reference
  originSessionId: bed7efe5-00c3-4604-b0a3-a5f34c05c853
  hub: hub_build-deps-e2e
  visibility: public
---

**Symptom (2026-07-13):** instance-wide `500` on `user_status` (heartbeat + AccountMenu), and it would hit calendar/contacts/DAV too. Apache error log (NOT nextcloud.log — it's a class-load fatal):
```
PHP Fatal error: Declaration of Sabre\CalDAV\Xml\Property\SupportedCalendarComponentSet::xmlSerialize(Sabre\Xml\Writer $writer)
must be compatible with Sabre\Xml\XmlSerializable::xmlSerialize(Sabre\Xml\Writer $writer): void
in /var/www/html/3rdparty/sabre/dav/lib/CalDAV/Xml/Property/SupportedCalendarComponentSet.php:71
```

**Root cause:** `openregister/lib/AppInfo/Application.php` `register()` does `include_once __DIR__.'/../../vendor/autoload.php'` on **every request** (needed for OR's credential-broker deps). OR's `sabre/vobject` (used for calendar/contact parsing — `VObject\Reader`, `RRuleIterator`) pulled **sabre/xml 4.1.0** into `vendor/`, whose `XmlSerializable` interface declares `xmlSerialize(): void`. Core NC ships **sabre/xml 2.2.11** (no `: void`). OR's autoload registers 4.1.0 first → core's CalDAV classes (written for 2.x, no `: void`) fail the signature check → fatal. This is the [[apphost-blank-settings-nc34-load-order]] / [[ocp-stubs-autoloaded-brick-the-instance]] "OR vendor shadows core" trap, sabre flavour.

**Diagnose:** `find /var/www/html -name XmlSerializable.php -path '*sabre*'` → two copies; the one under `custom_apps/openregister/vendor` has `: void`, core's `3rdparty` doesn't. Confirm which pulls xml: `installed.json` shows `sabre/vobject … requires sabre/xml ^2.1||^3.0||^4.0` → composer picked 4.1.0.

**❌ Do NOT `rm -rf vendor/sabre`** — OR's autoload is an **optimized classmap** (97 Sabre entries) that `include`s exact file paths; deleting → "Failed to open stream" fatals, OR fully broken. (I tried; restore from backup.)

**Stopgap I applied (REVERSIBLE, and REVERTED by any `composer install`):** as root, remove `: void` from OR's vendored `vendor/sabre/xml/lib/XmlSerializable.php:33` so it matches core. PHP allows OR's own 4.x impls (with `: void`) against the now-untyped parent (child may add `: void`). `apachectl -k restart` (opcache). Fixed user_status→200 while keeping OR working. **This is a patch, not a fix — it vanishes on the next composer install.**

**DURABLE FIX (OpenRegister, source):** constrain `sabre/xml` to `^2.2` (match the platform) in OR's `composer.json` + `composer update sabre/xml`, so its bundled copy stops conflicting. Or better, mark platform-provided `sabre/*` so OR doesn't bundle them at all. Belongs on the OR branch (was `wip/public-audit-query-endpoint`, another session).

**⚠️ occ upgrade / needsDbUpgrade whack-a-mole:** while a parallel session bumps app `info.xml` versions (hermiq 0.1.50→.51→.52 on 07-13), any apache restart makes NC enforce the pending upgrade → **503 instance-wide with maintenance:false, needsDbUpgrade:true**. Clear with `occ upgrade` (routine). And a parallel `occ maintenance:repair` loop flaps maintenance mode — do NOT auto-clear it on a tight loop (that lets requests hit a mid-repair DB → 500s; I made that mistake). See [[devenv-custom-apps-mount-desync-fix]].
