---
name: a-workspace-vendor-can-be-stale-against-its-own-lock
description: apps-extra/<app>/vendor can hold older packages than its composer.lock says, so a matching lock is no proof the vendor is current; compare vendor/composer/installed.json to the lock
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-stale-world
  visibility: public
---
Measured 14 Nov 2026 (merge lane MERGE6). shillinq's workspace `composer.lock` pins nextcloud/ocp v35.0.1, which has
`IAppManager::isEnabledForAnyone`, but `vendor/nextcloud/ocp` was a root-owned copy from 2025 without it, and
`vendor/composer/installed.json` did not list ocp at all. The merge lane copied workspace vendors whenever the locks
matched, so shillinq 2959 went RED four times on 16 "method does not exist" mock failures that CI never had. Drift was
also present in procest, portaliq and openbuild (phpstan, symfony/yaml, twig).

Rule: a lock match is not a vendor match. Check `installed.json` versions against the lock
(`~/sig-lanes/merge3/bin/vendor_ok.py <dir>`), or run `composer install`. When a "missing method" mock failure
shows up only locally, suspect the vendor first. Related: [[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]].
