---
name: splitchunks-without-script-tags-breaks-boot
description: Adding webpack splitChunks with chunks:'initial' requires new <script> tags in the PHP templates — omit them and the app never mounts, while every size metric IMPROVES
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---

# A smaller bundle that never boots (2026-08-20, shillinq)

A bundle-hygiene change split Vue/vue-router/pinia and nc-vue into `shared-vendor` / `shared-nc-vue` cache groups using `chunks: 'initial'` + `enforce: true`. **`initial` means webpack's runtime does NOT lazy-load them — they must already be on the page.** `templates/index.php` and `templates/settings/admin.php` were never given the matching `Util::addScript()` calls.

Result: execution dies at the first `require()` of Vue, before `createApp()`/`.mount()`. One shared entrypoint serves all ~595 pages ⇒ **every page in the app failed**. E2E went 5 failed/261 passed → **189 failed/78 passed**.

🔑 **The metrics all improved while the app was dead**: js/ 68.6→29.4 MiB, main entrypoint 11.89→8.74 MiB, 30 source maps removed, vitest 205/205, all gates green. Measuring the entrypoint's SIZE is not measuring that it BOOTS.

🔑 **Proof lives in the built artifact**: `shillinq-main.js`'s webpack runtime literally contains the strings `"shillinq-shared-vendor"`/`"shillinq-shared-nc-vue"` as chunks it expects installed. Grep the built entry for its own chunk names and check each is script-tagged.

⚠️ **The config was copied from pipelinq; the TEMPLATE half was not.** When porting a build config between apps, port every file it depends on — pipelinq's own `templates/index.php` already had the three `addScript` lines.

⚠️ **How it hid**: it merged at PARITY because E2E was already red for an unrelated reason (a spec's server-side reset contaminating parallel workers). A total app breakage fit inside an existing failure. 🔑 **On a red base, parity hides catastrophes — before merging anything that touches boot/build, verify the app LOADS, not just that the failing set is unchanged.**

Diagnosis that worked: census the failure signatures (all page-agnostic timeouts, zero label/URL mismatches) ⇒ not test staleness; untouched pages failing identically ⇒ not the restructure; bundle SMALLER ⇒ not payload; then read the built runtime.

Related: [[measure-the-entrypoint-not-the-chunk]], [[parity-not-green-is-the-merge-gate]], [[server-side-reset-contaminates-parallel-workers]], [[stale-node-modules-green-build-broken-app]].
