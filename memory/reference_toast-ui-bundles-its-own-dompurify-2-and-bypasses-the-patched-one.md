---
name: toast-ui-bundles-its-own-dompurify-2-and-bypasses-the-patched-one
description: "nextcloud-vue's markdown editor (toast-ui) sanitises with its own bundled DOMPurify 2.3.3, which Dependabot cannot see; nc-vue 24t2s pre-sanitises through DOMPurify 3, and raising nc-vue's DOMPurify peer floor to 3.4.17 was held because 15 apps would hit a peer conflict."
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

Security sweep 29 Oct 2026 (SEC-PQ, SEC-DQ, SEC-OR, SEC-NCV2/3).
- toast-ui bundles DOMPurify 2.3.3 inside its build, so bumping the app's DOMPurify does not reach it; stored HTML could pass when someone opens the WYSIWYG view. Fix (24t2s): the nc-vue component runs every raw HTML block, inline tag, paste and setHTML through the patched DOMPurify 3 first; the test uses the real toast-ui build and a known 2.x bypass.
- SEC-NCV2 raised nc-vue's DOMPurify floor to 3.4.17; only dossiq, pipelinq, openregister, opencatalogi and keepiq were already on it, so the floor was left out until the other apps update their lockfiles.
**How to apply:** when closing an advisory, search built dependencies for bundled copies (`grep -r "DOMPurify" node_modules/<pkg>/dist`), and check every consumer's lockfile before raising a peer floor in nc-vue.

Related: [[admin-merge-when-every-red-is-inherited]]
