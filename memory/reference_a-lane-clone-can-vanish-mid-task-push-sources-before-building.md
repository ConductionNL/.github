---
name: a-lane-clone-can-vanish-mid-task-push-sources-before-building
description: "A lane clone under ~/sig-lanes/ can be deleted by another session's disk cleanup mid-task; commit and push the sources before building, thumbs or i18n, and count output files when the disk is full because a build reports N of N while image writes fail with ENOSPC."
metadata:
  type: reference
  node_type: memory
  hub: dev-environment
  visibility: public
---

On 2026-11-29 the clone `~/sig-lanes/design-review/lp-nav` (design-system, a launchpad board round) disappeared about 40 minutes into the work, before a single commit: the root volume had been at 100% (21 MB free) and another session's cleanup freed 26 GB and took the whole `design-review` directory with it. Four new boards, two edits, the registry, the build outputs and the English catalogues were redone from the session's own context.

In the same run, while / was full, `PIL.Image.save` and screenshot writes to the scratchpad failed with `OSError: [Errno 28] No space left on device`, yet `scripts/screens/build.py` had just printed `flattened 5 of 5, thumbnails 5 of 5`. A build's N of N counts work it attempted, not files that landed.

**How to apply:**
- Commit and push the sources the moment they exist (board `.dc.html` files, registry JSON), before the build, the thumbnails or the i18n steps. Then commit each generated layer (build outputs, catalogues) as its own commit and push again. A deletion can only destroy what is not on the remote.
- When `df -h /` shows the root volume (nearly) full, expect a cleanup from another session: push first, then continue.
- After any build or screenshot step on a full disk, count and stat the output files (`ls -la`), or open one; do not trust the N of N line.
- Writing a brief or ledger for a lane? Put it under `~/memcap-work/<lane>/`, not in the clone and not in `/tmp`.

Related: [[scratchpad-tmp-is-wiped-on-restart]] · [[a-full-disk-stalls-agents-with-no-visible-error]] · [[disk-cleanup-session-one-at-a-time-with-sig]] · [[a-rate-limit-kills-subagents-mid-task]] · [[clean-and-pushed-does-not-mean-idle]]
