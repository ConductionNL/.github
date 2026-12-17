---
name: merge-x-ours-drops-the-other-sides-appended-lines
description: "`git merge -X ours` on an append-only file such as COORDINATOR-QUEUE.md silently replaces the other session's appended line with yours; append conflicts must keep both sides"
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

On 13 Dec 2026 at 09:12Z I pushed a STOPPED line to `COORDINATOR-QUEUE.md` on `sig-pipeline/state` with a retry loop that merged using `git merge -X ours`. Another session (apps-extra-27) had appended its own STOPPED line at the same end of the file. `-X ours` resolved the conflicting hunk in my favour, and its line disappeared. The session noticed and re-added it a minute later, but it would otherwise have been lost.

**Why:** `-X ours` resolves only the conflicting hunks, but in an append-only file the conflicting hunk IS the other side's new lines. The merge exits 0, so nothing looks wrong.

**How to apply:**
- For append-only state files, resolve a conflict by keeping both sides. Take theirs, then re-append your own line on top of the fetched file; or use a union merge (`git merge-file --union`, or a `merge=union` attribute).
- Afterwards, verify with `git diff HEAD^2 HEAD -- <file> | grep -c '^-[^-]'`, which must be 0. Note that a grep like `^[-+][^-+]` misses lines that start with "- ".
