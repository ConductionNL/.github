---
name: git-mv-k-on-untracked-files-does-nothing-and-exits-0
description: "`git mv -k` on an untracked file silently skips it and still exits 0, so a `git mv -k ... || mv ...` fallback never runs and the file stays where it was"
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  harvested_from: d952d9bc-5771-4d93-948b-14b3d5bd1f78.md
  harvest_run: 2026-10-19-0900
  visibility: public
---

`git mv -k` means "skip move/rename errors". An untracked source is such an error, so git skips it
without a message and returns exit code 0. Seen 2026-09-27 in the design-system film work: a
`git mv -k <untracked> <dest> || mv ...` step reported success, the `|| mv` fallback never fired, and
the icon files were still in their old place. Re-checked 2026-10-19 in a fresh repo:
`touch a && git mv -k a b` exits 0 and `a` is unchanged.

**How to apply:** do not use `-k` as "move whatever you can" for a mix of tracked and untracked files.
Move untracked files with plain `mv` (or `git add` them first), and verify the destination exists
afterwards instead of trusting the exit code.
