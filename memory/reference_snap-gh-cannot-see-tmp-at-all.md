---
name: snap-gh-cannot-see-tmp-at-all
description: "gh is a snap here and snap confinement hides /tmp entirely — from a clone under /tmp it fails with \"fatal: not a git repository\", so --repo/--head with an inline body is the only way"
metadata:
  node_type: memory
  type: reference
  originSessionId: 3d7b79db-d70f-4f7d-9e7a-668d3fb3de88
  modified: 2026-08-29T16:15:20.380Z
  hub: dev-environment
  visibility: public
---

2026-08-29. `gh` on this machine is installed as a **snap**, and snap
confinement hides `/tmp` completely. This is broader than the `--body-file`
limitation I had recorded before.

**What actually happens.** Run `gh` with your cwd inside a clone under
`/tmp/claude-1000/.../scratchpad/<app>` and it does not fail on the body file —
it fails on the repository itself:

    fatal: not a git repository

because `gh` cannot see the path at all, so it cannot find `.git` to infer the
repo or the branch. Putting the `--body-file` inside the repo directory does NOT
help, which is the workaround I had been telling agents to use. It is wrong
whenever the clone lives under `/tmp`.

**The workaround that works** — run `gh` from a path it CAN see, and tell it
everything explicitly:

    cd /home/rubenlinde
    gh pr create --repo ConductionNL/<app> --head <branch> --base development \
      --title "..." --body "$PRBODY"

`--repo` and `--head` replace what it would have inferred from the working
directory, and the body goes inline rather than through a file.

**Better still: do not clone into `/tmp`.** The scratchpad is the documented
place for temporary files, but a clone you intend to run `gh` against belongs
somewhere `gh` can read — e.g. under `/home/rubenlinde/.cache/`. Note the other
tension: `/tmp` here is also wiped on restart and sits on the root filesystem
that hit 100% during this session, so clone location deserves a moment's thought
either way.

Related: the same session hit `ENOSPC` from a full disk that npm reported as
`TAR_ENTRY_ERROR` buried under ~40 deprecation warnings, which reads as a
dependency conflict rather than a full disk — see [[dev-environment]].
