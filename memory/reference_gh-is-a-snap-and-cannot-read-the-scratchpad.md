---
name: gh-is-a-snap-and-cannot-read-the-scratchpad
description: "gh --body-file with a /tmp/claude-1000 path fails with \"no such file or directory\" even though the file exists"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3359c6cc-2b85-4e73-b5fd-bf13e7aee242
  modified: 2026-09-04T04:24:16.320Z
  hub: dev-environment
  visibility: public
---

`gh` on this host is a **snap**, so it is confined and cannot read
`/tmp/claude-1000/…` — the session scratchpad. Writing a PR body there and
passing it works fine right up until `gh` opens it:

```
gh pr create --body-file $S/pr.md
open /tmp/claude-1000/.../pr.md: no such file or directory
```

The file **does** exist (`ls` and `[ -f ]` both confirm it). The error is
confinement, not a missing file, and it reads exactly like a path typo, so
the instinct is to go re-check the path and the working directory.

🔑 **Pipe it on stdin instead**, which crosses the sandbox boundary as a file
descriptor rather than a path:

```bash
gh pr create --base development --head <branch> --title "…" --body-file - < $S/pr.md
```

Same applies to any other `gh` flag taking a path (`--body-file`,
`--notes-file`). The unrelated `WARNING: cannot start document portal: dial
unix /run/user/1000/bus` line on every `gh` invocation is the same snap
confinement talking and is harmless.

Related: [[hub_git-safety]].
