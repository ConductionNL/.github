---
name: launchpad-null-entity-loader-breaks-simplexml-load-file-in-every-app
description: CORRECTED 2026-10-02 - Nextcloud 34 core itself installs a null libxml entity loader in OC::init(), so simplexml_load_file() fails for every app under a booted NC 34; launchpad only repeats it
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---

**Correction (same day).** I first blamed launchpad: Reflection on `libxml_get_external_entity_loader()` named `custom_apps/launchpad/lib/AppInfo/Application.php` (its `boot()` calls `libxml_set_external_entity_loader(fn () => null)`). That only named the LAST installer. Nextcloud 34 core installs the same null loader first, in `OC::init()` (`lib/base.php:655`, "prevent any XML processing from loading external entities"). Removing launchpad's line changes nothing; I dropped that branch before opening a PR.

What is true: under a booted Nextcloud 34, `simplexml_load_file()` / `DOMDocument::load()` of a local file returns false ("Failed to load external entity because the resolver function returned null"). thematiq's `CommandNamesTest` (reads `appinfo/info.xml` with `simplexml_load_file`) is red in a NC 34 container harness, while thematiq CI (NC stable35) is green.

**How to apply:**
- Read local XML as `simplexml_load_string(file_get_contents(...))`; launchpad's `ConnectionsDeclarationTest` already does.
- Reflection on the current loader names who set it LAST, not who set it first or alone. Before blaming an app for a process-wide setting, grep core (`lib/base.php`, `lib/private`) of the RUNNING server version, in the container, not the host checkout (the host's server tree lacked the line).

Related: [[temporal-correlation-is-not-causation-name-the-code-path]], [[hub_ci-lies]].
