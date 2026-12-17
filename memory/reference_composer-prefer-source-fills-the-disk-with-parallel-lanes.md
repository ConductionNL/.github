---
name: composer-prefer-source-fills-the-disk-with-parallel-lanes
description: "`composer install --prefer-source` leaves about 6.7 GB of vendor/ per openregister clone (every package's git history); 14 parallel local lanes filled the 503 GB disk on 2026-11-09. Use --prefer-dist (about 180 MB, under a minute, from the composer cache)."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

On 2026-11-09, between 19:34 and 19:55 UTC, the shared WSL disk (`/dev/sdd`, 503 GB) went from 78 GB free to 1.3 MB free. Six of the 14 local SIG R lanes had each run `composer install --prefer-source`, which left a vendor/ of 6.5 to 6.9 GB per clone, because every package is cloned with its full git history. Composer installs and git checkouts in every lane then failed with "Out of diskspace", and one lane's checkout left its working tree partly overwritten.

`env -u GH_TOKEN -u GITHUB_TOKEN COMPOSER_ALLOW_SUPERUSER=1 composer install --prefer-dist --no-interaction` in the same clone took 37 s and produced a vendor/ of 182 MB, with phpunit, phpcs and phpstan present, served from `~/.cache/composer` (17 GB).

**How to apply:** local lane prompts and briefs say `--prefer-dist`, never `--prefer-source`. Cloud lanes have their own disk and are not affected. When the disk fills during a lane run, run `du -sh ~/sig-lanes/local/*/vendor` first.

Related: [[disk-cleanup-traps]] [[disk-cleanup-session-one-at-a-time-with-sig]]
