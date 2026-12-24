---
name: ruben-checkouts-convert-crlf-to-lf
description: "A colleague reported on 2026-02-24 that files committed from Ruben's environment flip from CRLF to LF, so PRs show whole-file indentation changes; check line endings before opening a PR on repos that carry CRLF files"
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  harvested_from: prompts-2026-02.md
  visibility: public
---

On 2026-02-24 Ruben relayed a colleague's review note: "Bij Ruben gaan alle bestanden van CRLF naar LF". His Softwarecatalogus PRs showed many files as fully changed (apparent indentation changes) because line endings were rewritten in the WSL checkout, which made the PRs unreadable. Ruben asked to fix it so PRs come out normal.

Not re-verified since; the cause (git `core.autocrlf`, an editor, or a formatter) was not recorded in the prompt.

**How to apply:** on a repo that contains CRLF files, run `git diff --stat` and `git diff --ignore-cr-at-eol --stat` before committing; if the counts differ sharply, line endings changed. Restore the original endings (or add a `.gitattributes`) before opening the PR.
