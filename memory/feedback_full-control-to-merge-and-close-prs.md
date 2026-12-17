---
name: full-control-to-merge-and-close-prs
description: "1 Nov 2026 Ruben: 'you may merge and close any PR on my name, take full control' - standing authority to merge or close any PR authored under his GitHub account, still bounded by verification and the private-advisory rules"
metadata:
  node_type: memory
  type: feedback
  hub: hub_release-and-branch-protection
  originSessionId: f8924ac5-b8db-4ba0-acb8-fa9ba5141373
  visibility: public
---

Ruben, 1 Nov 2026, answering an AskUserQuestion about held PRs: "you may merge and close any pr on my name, take full control".

**Why:** he was away and held PRs were waiting on him for a day. He wants the coordinator to clear them rather than park them.

**How to apply:**
- Merge or close any PR authored under his account. This widens the earlier standing approval (SIG/debt PRs with only inherited reds) to all of his PRs.
- It does NOT waive verification: a merge still needs CI showing only inherited reds, or a SAFE review for REVIEW PRs.
- It does NOT waive the private-advisory rule: security fixes stay private until he publishes them.
- It does NOT cover PRs authored by other people, and it does not override another session's ownership of its own PRs unless that session agrees. For example, the screens session merges its own dossiq/portaliq PRs.
- Closing: say why in a one-line comment on the PR.

Related: [[local-verify-then-admin-merge]], [[fleet-sig-five-star-programme]], [[a-users-permission-to-the-coordinator-does-not-transfer-to-a-lane]].
