---
name: find-is-bfs-newermt-silently-empty
description: "`find` on this box is bfs, which REJECTS -newermt: the error goes to stderr, stdout is empty, and an idle-detection test built on it flagged 365 of 365 session dirs — including the live one — as safe to delete"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3b741a08-1cd4-4bd4-95d4-c49a3a48f35e
  modified: 2026-08-16T10:37:58.558Z
  hub: evergreen-refs
  visibility: public
---

🔴🔥🔥🔥 **`find` here is `bfs`, not GNU findutils, and it does not support
`-newermt`.**

```
$ find "$dir" -type f -newermt '3 days ago' -print -quit
bfs: error: bfs -S dfs -regextype findutils-default … -newermt "3 days ago" …
```

The error goes to **stderr**. With `2>/dev/null` — which any cleanup script
has, to suppress permission noise — **stdout is empty**, and empty is exactly
what "no recent files here" looks like.

## What that cost, measured 2026-08-16

A disk-cleanup idle test built on it reported **365 of 365** session
scratchpad dirs as idle >3 days, *including the live session writing files
that second*. Deleting on that verdict would have destroyed the running
session's own working state.

Caught only because 365/365 is impossible on its face. Nothing in the output
said "error" — the script exited 0 with a clean-looking tally.

✅ **`-mtime` works.** Same directories, correct predicate:

```
-newermt '3 days ago'  ->  365 of 365 "idle"     (every check errored)
-mtime -3              ->   39 of 365 idle        (correct)
```

🔑 **Before trusting any find-based predicate on this box, prove it can say
NO**: run it against a directory you just wrote to and confirm it returns a
hit. A predicate that never fires is indistinguishable from one that always
passes.

🔑 **Never `2>/dev/null` a predicate whose emptiness is the decision.** Capture
stderr and check it, or check the exit code — `bfs` exits non-zero here, so
`|| return` would have caught it too.

⚠️ Applies to any GNU-only flag, not just `-newermt`: `-printf` and
`-regextype` semantics also differ. Prefer POSIX-portable predicates
(`-mtime`, `-size`, `-name`) in scripts on this box.

Related: [[verification-instruments-that-truncate]] ·
[[wsl-disk-cleanup-levers-2026-07]] (the cleanup this broke) ·
"a silenced error and a clean result are the same empty string".
