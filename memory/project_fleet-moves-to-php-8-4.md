---
name: fleet-moves-to-php-8-4
description: "16 Dec 2026: Ruben decided the whole Conduction fleet (20 apps) raises its minimum PHP from 8.3 to 8.4 at once; lanes php84-<app> + php84-ci"
metadata:
  type: project
  node_type: memory
  hub: hub_programmes
  visibility: public
---

Ruben, 16 Dec 2026: every fleet app moves to PHP ^8.4 (composer require + platform, info.xml min-version, workflow callers, 8.3 test legs dropped). Lanes `php84-<app>` (priority 8, brief app-lanes/prompts/php84.md on sig-pipeline/state) and `php84-ci` (.github quality.yml defaults).

**Why:** security fixes that need PHP 8.4 could not be installed (integriq's azjezz/psl advisory via php-soap/veewee, 16 Dec), and main tests only the newest PHP since the matrix split (ADR-142).
**How to apply:** new apps start on 8.4; customers on PHP 8.3 cannot install new releases after this; do not reintroduce 8.3 legs.

Related: [[feature-branch-model]] [[one-coordinator-account-and-a-worker-pool]]
