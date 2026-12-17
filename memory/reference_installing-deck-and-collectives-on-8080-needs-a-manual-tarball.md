---
name: installing-deck-and-collectives-on-8080-needs-a-manual-tarball
description: "The appstore route fails on :8080, and a stale custom_apps/deck bind mount blocks it, so Deck 1.18.6 and Collectives 4.7.1 were installed from the release tarball."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Done 26-27 Oct 2026 for the example-set parts `deckCards` and `collectivesPages`.
- `occ app:install deck` said "already installed": `custom_apps/deck` is a bind mount whose source is the gitignored folder `apps-extra/openregister/custom_apps/deck` and held Deck 1.16.5 (supports NC 32 only, never enabled, no `oc_deck_*` tables). `app:remove --keep-data` could not delete a mount.
- Fix: back the old code up, unpack the official release (Deck 1.18.6 for NC 34) into the same directory, `occ app:enable deck`.
- Collectives: `app:install collectives` answered "not found on the appstore" (the appstore lists 4.7.1 for NC 34); the cause was most likely the stackiq Guzzle 8 shadowing (see an-app-shipping-guzzle-8-breaks-every-outgoing-request). Installed the GitHub release tarball as www-data into the container's writable `custom_apps`; 4.7.1 needs Teams (circles), already on.
- Checks that nothing else moved: no `occ upgrade`, appstoreenabled back to false, all mounted clones the same HEAD and clean before and after.
**How to apply:** before an appstore install on :8080 look for an existing `custom_apps/<app>` mount; install optional apps from the release tarball and leave appstoreenabled false.
