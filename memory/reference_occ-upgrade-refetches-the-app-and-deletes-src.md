---
name: occ-upgrade-refetches-the-app-and-deletes-src
description: "`occ upgrade` re-downloads a fleet app from the App Store, silently replacing a docker-cp deployment; the released package ships no src/, and src/manifest.json is load-bearing at runtime, so /api/metrics degrades to two gauges."
metadata:
  node_type: memory
  type: reference
  originSessionId: 8bc7dafc-e39d-442f-a2e7-ef148542c47c
  modified: 2026-09-07T20:00:00.000Z
  hub: dev-environment
  visibility: public
---

🔴🔥 **`occ upgrade` RE-FETCHES THE APP FROM THE APP STORE AND OVERWRITES WHAT
YOU DEPLOYED.** Measured 2026-09-07 on `iq-e2e-nextcloud-1`: `docker cp` of the
working tree, then `occ upgrade` to make repair steps run, and the log says
`Update app integriq from App Store`. `appinfo/info.xml` came back at the
RELEASED version (0.4.0) while `lib/` was still the branch's. The result is a
hybrid that is not a build of anything, and every measurement taken against it
is worthless.

🔑 `occ config:system:set appstoreenabled --value=false --type=boolean` first.

🔴🔥 **`src/` IS LOAD-BEARING AT RUNTIME AND THE RELEASED PACKAGE DOES NOT SHIP
IT.** OpenRegister's AppHost reads `<app>/src/manifest.json` for the
**observability metric descriptors**, the deep links and the store manifest.
Deploy without `src/` and `/api/metrics` answers **200** with only the implicit
`{app}_info` and `{app}_up` gauges — 2 series instead of 46. Three
`prometheus-metrics.spec.ts` specs go red against code that is fine, and the
same specs are GREEN on CI.

## The decoy I chased first

The instance carries duplicate schema rows (`application: integriq.demo`) with
the SAME `title` as the live ones, and `IntegriqMetricsProvider` resolves
schemas **by title**, returning the first match. That looks like a perfect
explanation. It is not: renaming all 54 demo titles changed nothing, and
restoring `src/` fixed it with the demo titles back as they were.

🔑 **A hypothesis that explains the symptom is not the cause.** Test it by
changing it back.

## Deploy list that actually works

`appinfo lib src js l10n templates vendor css img scripts configuration
configurations examples` + `composer.json`. Script:
`/home/rubenlinde/iq-e2e-logs/redeploy-integriq.sh`.

Related: [[a-green-development-may-simply-not-have-run]] · [[read-the-exit-code-not-the-summary-line]]
