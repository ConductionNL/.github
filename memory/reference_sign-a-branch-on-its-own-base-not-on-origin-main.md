---
name: sign-a-branch-on-its-own-base-not-on-origin-main
description: "A push script that adds sign-offs with `git rebase --signoff origin/main <branch>` moves the branch onto a newer main, so its tree changes and the \"tree unchanged\" check stops the run; sign on the branch's own merge-base."
metadata:
  node_type: memory
  type: reference
  hub: hub_git-safety
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-11-27T13:09:12.960Z
  visibility: public
---

On 27 Nov 2026 Ruben ran push-25nov-a11y.sh for nextcloud/tables: it signed #3214-#3217 fine, then ran
`git rebase -q --signoff origin/main fix/noid/edit-application-focus`. Main had gained two Transifex commits
since the branch was cut, so the rebase also moved the branch, its tree differed, and the safety check
stopped the script before any push. Nothing was lost, but nothing was pushed either and Ruben had to run a
second script.

**How to apply:** in a signing script, rebase onto the branch's OWN base:
`git rebase --signoff "$(git merge-base origin/main <branch>)" <branch>`, or a base sha recorded when the
branch was built. Never onto a moving ref. The tree check is right to stop such a run; keep it.
Related: [[a-review-check-by-new-comments-misses-unanswered-threads]].
