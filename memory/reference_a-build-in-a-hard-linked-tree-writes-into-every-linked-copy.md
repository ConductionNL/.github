---
name: a-build-in-a-hard-linked-tree-writes-into-every-linked-copy
description: Webpack writing js/ in place in a mount whose built files are hard-linked overwrites every other copy sharing those inodes, including other sessions' clones
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  visibility: public
---
On 07 Oct the round-3 dossiq lane ran `npm run dev` in the :8080 procest mount. About 29 files in `js/` were hard links shared with lp-live/dossiq-copy, its .bak-pixlane backup and `~/memcap-work/dossiq-deelzaak2` (another session's clone). Webpack writes a file in place, so all four copies got that build. The originals were gone. They were untracked build output, so a rebuild restores them, but the other session's live checks would have served a foreign build in silence.

The hard links came from `cp -al` "hard-linked copies", made to save disk.

**How to apply:** before building in a tree, check `find js -links +1 | head`. If any file has more than one link, delete the built outputs first (`rm js/*`), which breaks the links, then build. Hard-link dependencies (node_modules) only, never build-output folders. Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]].
