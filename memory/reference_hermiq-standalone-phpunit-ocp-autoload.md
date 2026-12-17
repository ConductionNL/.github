---
name: hermiq-standalone-phpunit-ocp-autoload
description: "Making a Conduction NC app's PHPUnit suite run standalone (CI) — OCP autoload + OC stubs"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4bab192c-7322-425b-9b06-72d2f35d21ae
  hub: evergreen-refs
  visibility: public
---

Conduction NC apps run `composer test:unit` in CI standalone (php:8.3-cli, no NC server).
Two traps make the whole suite error until fixed (both hit in hermiq):

1. **`tests/bootstrap.php` calls `\OC_App::loadApps()`** even when `../../../lib/base.php`
   is absent (standalone) → "Class OC_App not found". Guard it:
   `if (!defined('OC_CONSOLE') && file_exists('.../lib/base.php')) { require base.php; if (class_exists('\OC_App')) OC_App::loadApps(); }`.

2. **`nextcloud/ocp` ships `OCP\*` files but declares NO autoload** → every test errors
   "OCP\IRequest does not exist". Add to composer.json `autoload-dev.psr-4`:
   `"OCP\\": "vendor/nextcloud/ocp/OCP/"`.

3. **Mocking file interfaces** (IRootFolder extends private `OC\Hooks\Emitter`, not in OCP
   stubs) → "Interface OC\Hooks\Emitter not found". Add a stub
   `tests/Stubs/OC/Hooks/Emitter.php` and register it via `autoload-dev.classmap`
   (`["tests/Stubs/OC/"]`) — composer silently DROPS a PSR-4 `OC\` prefix, so use classmap.

CI env recap [[ci-phpunit-env-vs-deployed-container]]: php:8.3-cli + `nextcloud/ocp`
stubs + `tests/Stubs/` (OCA\OpenRegister\*, OCA\Talk\*) — NO live NC/OR. Reproduce CI
locally: rsync app (minus vendor/node_modules) into a scratch dir, `docker run php:8.3-cli`
+ `composer install --ignore-platform-reqs` + phpunit (the local vendor omits ocp autoload).
Named-parameters phpcs sniff only fires on files in scope; `phpcs.xml` scopes `<file>lib</file>`
so tests/ aren't linted. See [[hermiq-nextcloud-hermes-port]].
