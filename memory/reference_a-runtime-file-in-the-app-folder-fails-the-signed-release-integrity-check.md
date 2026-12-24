---
name: a-runtime-file-in-the-app-folder-fails-the-signed-release-integrity-check
description: "An app that writes into its own app folder at runtime triggers Nextcloud's code integrity warning (EXTRA_FILE or INVALID_HASH) on a signed release, and a dev clone can never show it because unsigned apps skip the check."
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: a685307c-2d30-47c9-bc87-ffe41c354e83.md
  visibility: public
---

2026-10-02: a thematiq user saw the code integrity warning after applying their own background, logos and token set. thematiq wrote `css/custom-overrides.css`, uploaded sets and logos into its own app directory, which the signed release's `appinfo/signature.json` does not list, so Nextcloud reported `EXTRA_FILE`. A fleet audit of 20 apps found two more: learniq rewrote the shipped `l10n/ai-translated.json` when an admin marked a translation reviewed (`INVALID_HASH`), and `occ launchpad:i18n:export-strings` created `l10n/launchpad.pot`.

**Why it hides:** the :8080 clone has no signature, so Nextcloud skips the integrity check there. Reproduce only against a signed tarball (unstable pre-releases are signed): `occ integrity:check-app --path=<extracted app>`. Control: add back the file the old code wrote; the check must report `EXTRA_FILE: css/custom-overrides.css`.

**Fix pattern:** runtime files go to `IAppData` (thematiq #811: a runtime file store plus a public serving route and a repair step that moves existing files), or refuse to write when the folder is a signed release (learniq #1640 answers 409; launchpad #764 adds `--output`). A test that hashes the whole app folder before and after an admin session proves nothing was written there.

Related: [[seven-fleet-apps-cannot-publish-a-release]] [[conduction-vs-nextcloud-cicd]]
