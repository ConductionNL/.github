---
name: run-phpunit-in-a-worktree-copy-vendor
description: "PHPUnit in a git worktree needs only a COPIED vendor/ — not the dev container. A symlinked vendor silently tests the MAIN checkout instead, because composer computes $baseDir from the vendor location."
metadata:
  node_type: memory
  type: reference
  originSessionId: f94c23e0-0538-41fe-9c72-076308ca19e6
  modified: 2026-08-10T16:14:45.446Z
  hub: evergreen-refs
  visibility: public
---

2026-08-10, shillinq. I spent most of a session believing "PHPUnit needs the
container, and the container bind-mounts the main checkout, so I cannot test my
worktree" — and paid a **~12-minute CI round-trip per fix**. That premise was
wrong.

## The tests never needed Nextcloud

`tests/bootstrap-unit.php` requires only `vendor/autoload.php` and
`vendor/nextcloud/ocp/`, both **worktree-relative**. No `lib/base.php`, no
running instance. The only thing missing from a fresh worktree is `vendor/`.

```bash
cd <worktree>
mkdir -p vendor && cp -r <main-checkout>/vendor/. vendor/
php vendor/bin/phpunit -c phpunit.xml --no-coverage      # 2.5 min, not 12
```

## 🔑🔥 COPY, never symlink — and this is the whole point

`vendor/composer/autoload_psr4.php` contains **zero absolute paths**; it
computes

```php
$vendorDir = dirname(__DIR__);
$baseDir   = dirname($vendorDir);
```

at runtime. So the PSR-4 root follows **wherever vendor physically sits**:

- **copied** into the worktree → `OCA\App\` resolves to the *worktree's* `lib/` ✅
- **symlinked** to the main checkout → Node/PHP realpath the link, `$baseDir`
  becomes the *main checkout*, and you silently run the suite against the code
  you did not change ✅ green, ⚠️ meaningless.

Verify before trusting a run:
```bash
php -r '$d=require "vendor/composer/autoload_psr4.php"; echo $d["OCA\\App\\"][0];'
```

**Free positive control:** if the branch renames or adds a class, its presence
proves which tree loaded. Here `MandateEnforcer` existed only in the worktree —
a main-checkout load would have fatalled on class-not-found.

⚠️ `cp -r src/vendor dest/vendor` when `dest/vendor` already exists creates
`dest/vendor/vendor`. Use `cp -r src/vendor/. dest/vendor/` and check the file
count matches the source. `cp -al` (hardlinks) failed here on root-owned files
and left **directories without files** — 0 files under `vendor/nextcloud/ocp`
while the tree looked present.

⚠️ Host PHP was 8.2 and CI uses 8.3/8.4; the suite ran fine on 8.2. Don't
assume you need the container's PHP either.

Related: [[hermiq-phpunit-via-nextcloud-container]] (the container
route, and the same mounted-vendor trap), [[e2e-silently-targeted-shared-nextcloud-container]],
[[isolated-clone-build-wave-vendor-symlink-hazard]].

- 2026-11-19: hit again by the launchpad merge lane (worktree symlinked another worktree's vendor/, PHPUnit tested that lib/ silently). Now in BUILD briefs: give every worktree its own composer install.
