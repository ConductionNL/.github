---
name: gh-snap-private-tmp
description: gh CLI is snap-confined — cannot read /tmp body files; pass --body inline
metadata:
  node_type: memory
  type: reference
  originSessionId: e268cc35-292f-4328-8b89-1f1f2efa3955
  hub: dev-environment
  visibility: public
---

The `gh` CLI in this WSL env is installed as a **snap** (path `/home/rubenlinde/snap/gh/...`). Snap strict confinement gives it a **private `/tmp`**, so `gh issue create --body-file /tmp/foo.md` (and any `--*-file` pointing at /tmp) fails with `open /tmp/...: no such file or directory` even though the file exists for the shell.

**Fix:** inline the content so bash reads the file and passes it as an argument (snap can't block args): `gh issue create --body "$(cat /tmp/foo.md)"`. Or put the file under `$HOME` (snap `home` interface allows that). Network `gh` subcommands (pr/issue create, merge) otherwise work fine.

Separately: plain Bash that needs **network AND a /tmp file** may run in a harness sandbox with an isolated /tmp — use `dangerouslyDisableSandbox: true` for those. Related: [[app-served-paths]].
