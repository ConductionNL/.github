---
name: wip-preserve-conflict-markers
description: WIP-preserve commits can bake merge-conflict markers into files — grep before merging/pushing preserved branches
metadata:
  node_type: memory
  type: reference
  originSessionId: e44bda5b-d8eb-4063-b2ef-7eed9c68318b
  hub: ops-incidents
  visibility: public
---

2026-07-06 incident (openregister): the automated "chore: preserve WIP before development sync" commit on `ci/composer-auth` had captured 18 files containing `<<<<<<< HEAD` conflict markers from an earlier interrupted sync. A later `git add -A` + merge + push carried them onto origin/development — `lib/Service/SemanticTypeResolver.php` was PHP-fatal on the shared branch. Fixed in openregister `29ab9f970` (restored the origin/development side per file; re-added the one genuine WIP block, the credential-broker service alias in Application.php).

**Why:** git treats committed marker text as ordinary content — merges auto-succeed around it; nothing flags it.

**How to apply:** before merging or pushing any WIP-preserve/auto-committed branch, run `grep -rln '^<<<<<<< ' --exclude-dir=vendor --exclude-dir=node_modules .` and `php -l` changed PHP files. When resolving baked markers: the `>>>>>>> origin/development` side is canonical; diff the result against the clean dev commit to isolate genuine WIP worth re-adding. Also: bind-mounted app dirs may need `docker exec nextcloud chown -R 1000:1000 <path>` before git can update lib/ files.
