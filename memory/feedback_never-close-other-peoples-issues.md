---
name: never-close-other-peoples-issues
description: "Never close an issue opened by someone other than rubenvdlinde: write 'Refs #n' (not Fixes/Closes/Resolves) in PR text AND commit messages, comment when the fix lands, let the author close it (Ruben, 10 Dec 2026)."
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: ee88e17e-3fff-4d5c-bc58-f5ac6e6812db
  modified: 2026-12-10T11:02:17.851Z
  visibility: public
---

Ruben's rule of 10 Dec 2026, for every session, lane and agent: never close an issue opened by someone other than `rubenvdlinde`. Reference it with `Refs #n`, never `Fixes`/`Closes`/`Resolves`, comment on the issue when the fix lands, and let the author close it. If one was closed anyway, reopen it with a one-line comment.

**Why:** fleet runs closed 93 other people's issues on 8-10 Dec; they had to be reopened by hand.

**How to apply:** check the PR body AND every commit message. On repos that merge with merge commits (nextcloud/tables), a closing keyword in a commit message closes the issue on its own, even after the PR text says `Refs`. Rewording an already-pushed commit needs a signed force push that Ruben runs (first case: nextcloud/tables #3509 / #3488, `~/tables-lanes/push-10dec-3509.sh`). Put the rule in every lane brief. Related: [[closing-keywords-do-not-close-issues-on-a-merge-into-development]], [[never-merge-other-developers-prs]].
