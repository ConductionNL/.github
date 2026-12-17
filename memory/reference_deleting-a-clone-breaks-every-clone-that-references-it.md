---
name: deleting-a-clone-breaks-every-clone-that-references-it
description: "A git clone made with --reference (or --shared/alternates) borrows the other clone's object store; deleting that \"merged, unused\" clone silently breaks every lane clone that pointed at it"
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: e7f5038b-4a0d-433d-b9dd-e4a887517d1d
  modified: 2026-10-30T14:33:04.039Z
  visibility: public
---

30 Oct 2026: to free disk I deleted the merged dossiq batch clones `R20/INT-DQ-b50..b65`. Two measurement/build lanes (R36-B, R36-C) had made their dossiq clones with `git clone --reference R20/INT-DQ-b57/...`, so their `.git/objects/info/alternates` pointed into a folder that no longer existed: the clones lost their object store. Both had pushed their branches and recloned standalone, so nothing was lost, but only by luck.

**Why:** `--reference` / `--shared` makes a clone borrow objects from another repository instead of copying them. The borrowing clone looks complete until git needs an object that only lives in the lender.

**How to apply:**
- Before deleting any clone directory, grep for borrowers: `grep -rl "<dir>" ~/memcap-work/screens/round6/**/.git/objects/info/alternates` (or `find … -path '*objects/info/alternates' -exec grep -l <dir> {} +`). Delete only when nothing points at it.
- In lane briefs: "own STANDALONE shallow clone (`--depth 20`), never `--reference` another lane's clone". The shared lane rules (R20/LANES-28OCT-EVENING.md) already say to use shallow clones because `--reference` against pruned clones fails.
- Related: [[the-session-scratchpad-is-shared-by-every-subagent]], [[two-agents-in-one-checkout-corrupt-each-others-runs]].
