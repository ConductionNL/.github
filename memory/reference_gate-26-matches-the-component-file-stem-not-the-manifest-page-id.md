---
name: gate-26-matches-the-component-file-stem-not-the-manifest-page-id
description: hydra gate-26 discovers pages from src/views before the manifest, so its needle is the .vue file stem and a spec naming the manifest page id does not satisfy it.
metadata:
  type: reference
  node_type: memory
  hub: hub_release-and-branch-protection
  visibility: public
---

🔴 **gate-26 (visual-coverage) needles on the component's FILE STEM**, not on
the manifest page id, whenever the component lives under `src/views`/`src/pages`.
`_all_page_components()` unions the directory scan with the manifest map, and
the `dir` source wins, so `page['id']` is the stem.

Measured on filinq 2026-09-07: `src/views/dossier/DossierIndex.vue` is declared
in the manifest as page id `Dossiers`, the e2e suite drives it thoroughly and
the string `Dossiers` appears all over the corpus — and gate-26 still failed,
because the needles were `{DossierIndex}` and `{DossierDetail}`.

🔑 **The corpus masks comments** (.github#358: "a comment is not a baseline")
but KEEPS string literals, so `page.goto('/dossiers')` and a
`toHaveScreenshot('DossierIndex.png')` both count. A sentence saying you still
owe a baseline used to satisfy the gate that checks whether you have one.

🔑 **The fleet convention is a per-component test in
`tests/e2e/spec-coverage/page-components.spec.ts`**, whose test TITLE names the
component and whose assertions pin markup written in that template alone. An
unknown subpath under a Nextcloud app answers **200 with the SPA shell**, so
`toHaveURL`, a status check, or `expect(body).toBeVisible()` all pass for a
route that does not exist.

Run it locally: `python3 vendor/conduction/hydra-gates/hydra-gates/scripts/lib/check_visual_coverage.py .`
