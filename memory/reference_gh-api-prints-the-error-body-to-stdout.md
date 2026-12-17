---
name: gh-api-prints-the-error-body-to-stdout
description: "gh api writes a failed call's JSON error body to STDOUT, so \"non-empty output means found\" fails OPEN; it nearly marked never-pushed commits as merged and deletable"
metadata:
  node_type: memory
  type: reference
  originSessionId: 38432f84-e22f-42b4-90a8-e39ed5b58706
  modified: 2026-09-11T12:01:46.998Z
  hub: hub_ci-local-verdicts
  visibility: public
---

🔴🔥 **`gh api` prints the error body of a failed request to STDOUT, not stderr, and `--jq` does not run on it.** So `x=$(gh api ... --jq ... 2>/dev/null)` followed by `[ -n "$x" ]` treats every failure as a hit. `2>/dev/null` hides nothing, because the error never went to stderr.

**What it nearly cost (2026-09-11, disk cleanup).** A loss-free-deletion audit asked GitHub, for each clone with unpushed commits, whether the branch tip was the head of a merged PR (`repos/{o}/{r}/commits/{sha}/pulls`). For a commit GitHub has never seen, the API answers **422 "No commit found for SHA"**, and that JSON landed in the variable. So the exact case the check exists to protect, **work that was never pushed anywhere**, came back as "merged PR found", which means safe to delete. Only the mutation check caught it: a random SHA returned the error JSON instead of empty.

**How to apply:**
- Gate on the exit code AND the shape: `out=$(gh api ...) || return 0`, then accept only what a real hit looks like (`grep -E '^[0-9]+$'` for a PR number). Never on non-emptiness.
- Mutation-check any "does it exist remotely" predicate with a value that cannot exist (a random 40-hex SHA, a nonexistent repo) before trusting a verdict that leads to deletion. A predicate that fails open reports the same "yes" as one that passed. Same class as [[a-validator-that-passes-scalars-turns-a-blocking-rule-into-an-open-door]] and [[a-guard-test-must-be-mutation-checked]].

**The squash-merge test itself is sound once fixed:** a local branch tip that IS a merged PR's `head.sha` means everything local landed, even though `git rev-list <b> --not --remotes` calls it unpushed (the squash commit has a different SHA and the branch was deleted). A tip one commit past the PR head, or with no PR at all, means KEEP. Script: `~/.cache/diskscan/merged_check.sh`.
