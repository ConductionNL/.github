---
name: git-checkout-ours-on-a-conflicted-file-discards-the-whole-other-side
description: "resolving a conflict with git checkout --ours takes the entire pre-merge blob, silently discarding every unrelated change the other side made elsewhere in that same file"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  visibility: public
---

🔴🔥**`git checkout --ours <file>` TAKES THE WHOLE PRE-MERGE BLOB, NOT JUST YOUR
SIDE OF THE CONFLICTED HUNKS.** Every change the other side made **elsewhere in
that same file** is discarded, silently and with a clean exit.

2026-09-09, dossiq #2130: six conflicts, all in files a sibling PR also touched
(four l10n catalogues, `Notifier.php`, `NotifierTest.php`). Every hunk had an
**empty `development` side** — additions landing beside content that had
shifted, not competing edits. `--ours` was the obvious resolution and would have
thrown away `development`'s unrelated edits to the neighbours of those hunks,
including that day's AI privacy work in `Notifier.php`.

🔑 **Strip the markers in place, and assert each "theirs" side really is empty
before dropping it.**

## ⚠️ Zero deletions is NOT enough to prove a clean catalogue merge

`git diff --numstat` reading `30 0` per file proves nothing was deleted. It does
**not** catch a reflow that rewrote values in place. Compare **key by key**
against the other side's copy:

```
0 lost, 0 changed, 30 added   ← the check that actually holds
```

The 5 keys `development` gained while the branch was open were all present with
their original values. → [[reserialising-json-to-insert-one-key-rewrites-the-file]]

## 🔑 Merge, do not rebase, when a force-push guard is in play

A rebase needs a force-push; this workspace's guard blocks it and its own message
tells you to fetch-and-merge instead. The resulting push is a fast-forward.

⚠️ **Re-derive the invariant from the merged file, not from the diff.** After
merging, `KNOWN_SUBJECTS` was re-counted from the file (17: three from
`development` plus fourteen new), and the scanner's `>= 15` assertion was
re-checked against the merged tree — a merge is exactly the moment a scanner
that stopped matching would start passing on an empty scan.
