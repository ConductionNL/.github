---
name: a-silenced-git-push-hides-a-rejected-push
description: "`git push -q ... 2>/dev/null` followed by `git log -1` reports success even when the push was rejected as non-fast-forward; two state-branch brief changes sat unpushed for 20 minutes (23 Nov 2026)."
metadata:
  type: reference
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

On 23 Nov 2026 I pushed two BUILDER-LANE.md changes to the shared `sig-pipeline/state` branch with `git push -q origin HEAD:... 2>/dev/null; git log -1 --format=%h`. The cloud lanes push to that branch constantly, so the push was rejected (non-fast-forward). The command printed the local sha and looked like success. The next `git pull` then failed with "divergent branches", and that was the only sign.

**How to apply:** on a busy shared branch, never silence push stderr. Show `git push ... 2>&1 | tail -1`, then confirm with `git log --oneline origin/<branch>..HEAD | wc -l` = 0. On a rejection, fetch and MERGE (never rebase), then push again.

Related: [[two-agents-in-one-checkout-corrupt-each-others-runs]] [[the-instrument-answers-about-something-adjacent]]
