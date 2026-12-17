---
name: composer-install-in-a-hard-linked-vendor-writes-into-every-clone
description: "Running composer install inside a vendor/ made with `cp -al` rewrites the shared inodes, so every clone hard-linked to the same vendor gets the new autoload files and can break"
metadata:
  node_type: memory
  type: reference
  hub: hub_build-deps-e2e
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-31T08:11:41.467Z
  visibility: public
---

31 Oct 2026: lane BUILD-PQ6 ran `composer install` in an openregister clone whose vendor/ was hard-linked (`cp -al`) from another clone. composer rewrote files in place, so `vendor/composer/autoload_*.php` changed in every clone sharing those inodes (BUILD-DQ1, DATA-33, DATA-34, DQ-REINT). Those clones could no longer load dompdf or PhpWord.

**Why:** a hard link is the same file under two names. The lane rule says "hard-link vendor, never symlink" (a symlink autoloads the other clone's lib, see [[a-symlinked-vendor-autoloads-the-other-clones-lib]]), but a hard link is only safe while nobody writes to vendor/.

**How to apply:**
- In a hard-linked vendor, never run `composer install/update/require` or `composer dump-autoload`. If dependencies must change, first break the links: `rm -rf vendor && composer install` in that clone (or `cp -a`, not `-al`).
- Put this in lane briefs next to the hard-link rule.
- To repair the affected clones, run a fresh `composer install` in each (after `rm -rf vendor`).
