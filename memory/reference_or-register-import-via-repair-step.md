---
name: or-register-import-via-repair-step
description: "Apps that need to import their OR register descriptor on install/upgrade must use a Repair step, not a Migration — NC's lifecycle loads peer apps' autoloaders AFTER migrations"
metadata:
  node_type: memory
  type: reference
  originSessionId: c702c6d9-f4d3-4a3d-9064-7f49ee97a46e
  hub: or-gotchas
  visibility: public
---

When a Conduction app ships an OpenRegister register descriptor (e.g.
`lib/Settings/{appId}_register.json`) it MUST be imported into OR via a
**Repair step**, not via a Migration. This is the fleet pattern —
decidesk, procest, pipelinq, scholiq and the nextcloud-app-template
scaffold all do it this way.

**Why a Repair step, not a Migration:**

`occ app:enable {appId}` runs migrations BEFORE NC's "walk all enabled
apps' autoloaders" step. So in `Migration::postSchemaChange()` your
target app sees only its own PSR-4 paths registered — peer apps like
openregister are enabled but their `OCA\OpenRegister\…` classes are
NOT autoloadable. `class_exists('OCA\\OpenRegister\\Service\\ConfigurationService')`
returns `false`, the import silently skips, and the register never
gets created. (This is the bug that bit openconnector chain-B before
the Repair step was added in `a15ce208`.)

Three workarounds tried and discarded for the Migration path:
1. `Application::register()` calling `loadApp('openregister')` — causes
   a recursive DI loop on every web request (b421b9c8).
2. Calling `IAppManager::loadApp('openregister')` from inside the
   migration — looks like it succeeds, but in this command context
   NC's autoloader registration is lazy and `class_exists` still
   returns false.
3. `require_once $orPath . '/vendor/autoload.php'` directly from the
   migration — works, but fights NC's lifecycle and feels hacky.

The Repair step path works because NC runs repair-steps AFTER the
load-all-enabled-apps walk has fired, so DI resolves cleanly.

**The wire-up:**

```php
// lib/Repair/InitializeRegister.php
namespace OCA\<App>\Repair;
use OCP\Migration\IOutput;
use OCP\Migration\IRepairStep;

class InitializeRegister implements IRepairStep {
    public function __construct(
        private ContainerInterface $container,
        private IAppConfig $appConfig,
        private LoggerInterface $logger,
    ) {}

    public function getName(): string {
        return 'Initialize <App> register and schemas via ConfigurationService';
    }

    public function run(IOutput $output): void {
        if (class_exists('\\OCA\\OpenRegister\\Service\\ConfigurationService') === false) {
            $output->warning('<App>: OR not available — skipping');
            return;
        }
        $cs = $this->container->get('OCA\\OpenRegister\\Service\\ConfigurationService');
        $cs->importFromApp(appId: Application::APP_ID, /* + data, version if needed */);
    }
}
```

```xml
<!-- appinfo/info.xml -->
<repair-steps>
    <install>
        <step>OCA\<App>\Repair\InitializeRegister</step>
    </install>
    <post-migration>
        <step>OCA\<App>\Repair\InitializeRegister</step>
    </post-migration>
</repair-steps>
```

`<install>` covers first `occ app:enable`; `<post-migration>` covers
every subsequent `occ upgrade`. `importFromApp` is idempotent on version
match so running both is safe.

**Note on the template:** `nextcloud-app-template` ships
`lib/Repair/InitializeSettings.php` but its `appinfo/info.xml` is
**missing** the `<repair-steps>` block — every consuming app adds the
wire-up manually. Worth a template fix at some point.
