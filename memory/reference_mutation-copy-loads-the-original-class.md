---
name: mutation-copy-loads-the-original-class
description: "Mutating a container-local COPY of a Nextcloud app and running phpunit there loads the ORIGINAL class — the autoloader binds the namespace to the installed app id, so the mutation test reports GREEN having measured nothing"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-15T14:24:25.535Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

The safe-mutation recipe in [[mutation-test-through-a-bind-mount-shipped]]
— "mutate a container-local COPY, never the bind mount" — is right about
safety and **wrong about measurement** for Nextcloud apps.

```sh
cp -a /var/www/html/custom_apps/portaliq /var/www/html/custom_apps/portaliq-mut
sed -i '99s|return false;|return true;|' .../portaliq-mut/lib/.../Filter.php
docker exec -w .../portaliq-mut php vendor/bin/phpunit --filter FilterTest
#  -> OK (8 tests, 16 assertions)      <-- reads as "the mutation survived"
```

🔴🔥🔥🔥 **The suite passed because it tested the UNMUTATED original.**
Nextcloud's autoloader binds `OCA\Portaliq\` to the **installed app id**, so
`use OCA\Portaliq\...\Filter` resolves to
`/var/www/html/custom_apps/portaliq/lib/...` whatever the cwd is. A green
mutation run and a genuinely dead gate are the same output.

🔑 **Prove which FILE the class came from before believing any mutation result:**

```php
$r = new ReflectionClass(\OCA\Portaliq\Contribution\PortalContributionFilter::class);
fwrite(STDERR, $r->getFileName());   // -> .../custom_apps/portaliq/lib/... (the ORIGINAL)
```

## What works instead

For a **dependency-free** class, `require` the mutated file FIRST so PHP defines
the class before anything can autoload the original, then run the assertions in
a plain script:

```php
require $argv[1];                      // the mutated (or original) file
$f = new PortalContributionFilter();
// ...assert...
```

Run it against BOTH files. The original must hold every assertion (positive
control) and the mutant must break exactly the ones its branch owns. Measured:
flipping the malformed-target `return false` broke 1 of 4; flipping the
final no-match `return false` broke 2 of 4.

⚠️ You cannot simply run phpunit from the copy: `tests/bootstrap.php` boots the
real server and needs `custom_apps` — from `/tmp` it dies with
`Class "OC_App" not found`.

✅ A sibling under `custom_apps/` **is** container-local — `mkdir` there does not
appear on the host, so the copy itself is safe. It is only useless for loading.
Remove the copies afterwards.
