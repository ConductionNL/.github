---
name: rewriting-an-l10n-json-through-a-json-dump-explodes-the-diff
description: "Adding strings to a hand-aligned l10n JSON file by loading and re-dumping it with a JSON library throws away its column alignment and turns a 7-line change into an 875-line diff; insert the lines as text."
metadata:
  type: reference
  node_type: memory
  hub: hub_patterns-ci-gates-and-tooling
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

17 Oct 2026, adding seven Dutch strings to a design-system strings file: `json.load` + `json.dump` rewrote every line (the file aligns its values in columns), giving an 875-line diff for 7 new keys. Reverted and inserted the lines as plain text: diff 7 lines.
**How to apply:** before scripting an edit to any JSON catalogue, check its formatting (indent, alignment, key order); if a dump would not reproduce it byte for byte, edit as text or use the repo's own writer. Check `git diff --stat` before committing: a line count far above the change means the writer reformatted the file.

Related: [[jq-reformats-a-tab-indented-lockfile-end-to-end]] [[appending-l10n-keys-at-the-end-makes-every-branch-conflict]]
