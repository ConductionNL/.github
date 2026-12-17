---
name: simplexml-load-file-fails-inside-nextcloud
description: "simplexml_load_file('appinfo/info.xml') returns FALSE inside a booted Nextcloud (null external entity loader); tests reading info.xml pass locally and fail in CI. Use simplexml_load_string(file_get_contents(...))"
metadata:
  node_type: memory
  type: reference
  originSessionId: 726ab783-c245-417f-a019-4e0b46e189f6
  modified: 2026-10-15T18:12:49.055Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

A booted Nextcloud installs a null libxml external entity loader (`lib/OC.php` on stable35, `lib/base.php` on stable32). That loader also refuses the main document, so `simplexml_load_file()` on a file path returns `false` and a test that reads `appinfo/info.xml` sees no repair steps, no jobs, no version.

It passes locally (no server booted) and fails in CI's PHPUnit job that runs inside Nextcloud, often reported as "false is not false" or an empty list. Hit FOUR times in four days: pipelinq NameFormDestinationsTest (12 Oct), openregister DraftExpiryJobTest + DraftsExpiredCommandTest (#4600, 14 Oct), planninq BackfillAfterRegisterImportTest (#916, 15 Oct), openregister OpenSpecialRightsToEveryoneTest (#4641, 15 Oct).

**How to apply:** in every test that reads an XML file, use `simplexml_load_string(file_get_contents($path))`. Put this line in lane briefs that add repair steps or jobs, since those tests always read info.xml. Related: [[a-green-suite-exits-1-without-a-coverage-driver]] (another local-green, CI-red class).
