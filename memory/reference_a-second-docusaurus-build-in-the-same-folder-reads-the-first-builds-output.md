---
name: a-second-docusaurus-build-in-the-same-folder-reads-the-first-builds-output
description: Running docusaurus build twice in a Conduction doc site without clearing fails "Can't resolve '@site/build/img/ai-disclosure/PROVENANCE.md'" because the preset's static PROVENANCE.md lands in build/ and the second build picks it up; CI (fresh checkout) never sees it
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---
Seen 9 Dec 2026 in portaliq docs (preset 3.54.0, Docusaurus 3.10.2): the first build passes, a second build in the same folder fails with `Client bundle compiled with errors` / `Module not found: Can't resolve '@site/build/img/ai-disclosure/PROVENANCE.md'`. Not a React or dependency problem.

**How to apply:** before a local verification build run `npx docusaurus clear; rm -rf build .docusaurus`. Don't read a failing second build as a regression of the change under test. Related: [[a-bare-angle-tag-in-docs-markdown-breaks-the-docusaurus-build]].
