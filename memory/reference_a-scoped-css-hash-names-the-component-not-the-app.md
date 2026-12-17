---
name: a-scoped-css-hash-names-the-component-not-the-app
description: "Attributing a blocking overlay by its Vue scoped hash (data-v-xxxx) pointed at hermiq, which was DISABLED; the overlay was portaliq's own manifest setup wizard. A shared hash and a grep of occ app:list both answer about something adjacent."
metadata:
  node_type: memory
  type: reference
  hub: hub_ui-layer-traps
  visibility: public
---

2026-10-04, portal-design: portaliq's palette e2e failed three rounds on a modal that intercepted every click (`<span class="cn-wizard-dialog__progress-label">Laad de voorbeeldgegevens</span>` over a visible "Close tour" button). I tried to find the culprit app twice and was wrong twice.

**Wrong attribution 1: the scoped hash.** I grepped the built bundles for `data-v-27d51a62` and got hermiq, so I called it hermiq's companion. A Vue **scoped-style hash is derived from the component file, not from the app that bundles it** — `CnWizardDialog` lives in the shared `nextcloud-vue` lib, so every one of the 21 apps bundling that lib emits the SAME hash. The hash identified the component correctly and the owner not at all.

**Wrong attribution 2: `occ app:list | grep`.** `app:list` prints an `Enabled:` block and a `Disabled:` block. `grep hermiq` matched in the Disabled block and I read it as enabled; `occ app:disable hermiq` answered `No such app enabled`. Filter by SECTION: `occ app:list | awk '/^Enabled/{e=1;next}/^Disabled/{e=0}e'`.

**The actual owner** was portaliq itself: `src/manifest.json` declares a `setup` block (ADR-042) and a `walkthrough` block, and a shared runtime renders both. Grepping the app's own `src/` for `Wizard` found nothing, because the app never names the component; it only ships the DATA. The decisive grep was for the user-visible step label (`"Load the example data"`) across the SERVED bundles, which named `portaliq-main.js`.

🔑 **Attribute a rendered overlay by a string only ITS OWNER could have written** (a step label, a tour id, a route), never by a framework class name or a scoped hash.
🔑 **An app that declares UI as manifest data has no component to grep for.** Search `src/manifest.json` (and the schema's block names: `setup`, `walkthrough`) before concluding the app does not ship the feature.
🔑 **Never dismiss a first-run overlay by clicking it; turn it off at its source.** `CnWizardDialog` sets `:noClose="loading || !cancellable"`, so while a step loads there is no close button, no Escape and no backdrop click: a dismissal helper cannot win. The manifest names the flags — `setup.completionConfigKey`, `walkthrough.completionConfigKey` (per-USER preference) and the controller's own app-config keys. Here: `occ user:setting admin portaliq walkthrough_completed_version 1`, `occ config:app:set portaliq demo_data_decided --value=1`, `demo_dataset --value=none`.

Related: [[the-instrument-answers-about-something-adjacent]], [[i-asked-for-a-subset-and-then-reasoned-about-the-whole]], [[a-dismissal-helper-must-never-wait-for-the-thing-it-dismisses]].
