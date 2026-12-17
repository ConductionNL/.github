---
name: settings-footer-version-lags-one-release
description: "@nextcloud/vue's settings dialog footer prints the build-time global appVersion; apps defined it from package.json (pipelinq showed 0.1.0) and the release workflow bumps info.xml after the build, so use nc-vue's appVersionDefine with a `version` initial state"
metadata:
  type: reference
  node_type: memory
  hub: hub_platform
  harvested_from: a2e60d1a-3f96-4267-9c36-db609fd6c69e.md
  harvest_run: 2026-10-26-0903
  visibility: public
---

Cloud check 2026-10-08: pipelinq's user settings footer read "pipelinq 0.1.0". `NcAppSettingsDialog` prints `<app> <appVersion>`, and pipelinq's webpack set `appVersion` from `npm_package_version`. Reading `info.xml` at build time is still one release behind, because the shared release workflow builds before it writes the new version into `info.xml`.

Fix (nc-vue 2.73.1 + pipelinq #2325, dossiq #3485): `appVersionDefine(appId, fallback)` from `@conduction/nextcloud-vue/webpack` emits code that reads the page's `version` initial state at runtime (the app's controller provides it from `installed_version`) and falls back to the build version. Verified with a control: rewriting the initial state to `9.9.9-control` changed the footer.

**How to apply:** a version shown in the UI must come from the server at runtime, never from a build-time define.

Related: [[released-packages-shipped-without-src-manifest-json]]
