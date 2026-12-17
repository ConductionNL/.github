---
name: a-bare-angle-tag-in-docs-markdown-breaks-the-docusaurus-build
description: A literal <word> outside backticks in a Docusaurus .md page is read as an unclosed MDX/JSX tag and fails the whole docs build (end-tag-mismatch); [skip ci] merges hide it until documentation.yml is dispatched
metadata:
  type: reference
  node_type: memory
  hub: hub_build-deps-e2e
  visibility: public
---
portaliq #4079 (8 Dec 2026) wrote `says "Je bewerkt <page>"` in a tutorial. Docusaurus parses .md as MDX, so `<page>` is an unclosed JSX tag: documentation.yml failed with `end-tag-mismatch ... Expected a closing tag for <page>` and nothing published. The merge carried `[skip ci]`, so the failure only surfaced on the manual dispatch ([[docs-deploy-documentation-branch]]).

**How to apply:** placeholders go in backticks (`` `<page>` ``) or code blocks, or are written out in words. Before merging a docs change: `cd docs && npm ci && npx docusaurus build` (exit 0; broken-link notes on old pages are inherited) or at least `grep -nE '<[a-z]' <changed.md>` outside backticks/code fences.
