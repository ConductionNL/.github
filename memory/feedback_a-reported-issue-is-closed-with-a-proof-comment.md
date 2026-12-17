---
name: a-reported-issue-is-closed-with-a-proof-comment
description: "Ruben 17 Dec 2026 - a bug someone else reported is fixed, tested in a real Nextcloud and reported with a screenshot comment, but NEVER closed by us: PRs say Refs #n, not Fixes #n; the reporter closes"
metadata:
  node_type: memory
  type: feedback
  hub: working-style
  originSessionId: 8aebcba9-a0a0-4e07-a1cf-df324429ccd1
  modified: 2026-12-17T13:45:26.779Z
  visibility: public
---

17 Dec 2026. A colleague filed thematiq#3542-#3545 (Talk compact list, Talk dark ground, dark notification hover, header avatar) against cloud.conduction.nl. A pool lane fixed all four and I merged them; the `Fixes #n` keyword closed the issues with no word to the reporter. Ruben asked: "Did we fix his issues, test them locally and report back on them with a comment containing a screenshot proving that the issue is now fixed?" The answer was no, and one of the lane's "after" screenshots did not even show the reported state: the #3543 "conversation" shot still showed Talk's home, so the fix was unproven while its issue read closed.

**Rule:** a reported bug is done on our side when (1) it is fixed, (2) it is reproduced and checked in a real Nextcloud, preferably the environment the reporter used, and (3) the issue gets a comment with a screenshot of the same screen the reporter showed, in the same state (mode, page, open item), saying which release carries it.

**Never close someone else's issue** (Ruben, 17 Dec 2026: "Do not close isues from other people"). The reporter closes it after checking. So a PR for another person's issue says `Refs #n`, never `Fixes #n`/`Closes #n`/`Resolves #n`, because GitHub closes the issue on merge. If one slipped through, reopen it.

**Convention, decided by Ruben the same day:** split by author, enforced by a CI check. Our own tracking issues (opened by Ruben's account or an automation for an OpenSpec change) keep `Closes #N` for the traceability chain; anyone else's issue gets `Refs #N`. The source of the closing habit was our own tooling: the create-pr skill, the opsx-pipeline PR template, WayOfWork/contributing.md and hydra/agentic-workflow.md all said `Closes #N`, and my own lane brief said `Fixes #<n>`. Lane issue-link-convention updates those and adds the check.

**Workers never see this memory.** It lives only on the laptop; pool workers read `accounts/WORKER.md` on openregister `sig-pipeline/state`, their lane prompt and the queue's DECISION lines. A rule that matters to lanes must be copied into WORKER.md, or it does not exist for them (this one was added there on 17 Dec). Related: [[one-coordinator-account-and-a-worker-pool]].

**How to apply:**
- Look at every "after" screenshot yourself before calling an issue fixed. Check that it shows the exact state the report describes, not a neighbouring page.
- Lane briefs for issue fixes say: before/after of the reporter's exact steps, `Refs #n` in the PR (never Fixes/Closes), and the proof comment is written after a real-Nextcloud check.
- Screenshots need a public URL for a GitHub comment; committed images on a public branch work through raw.githubusercontent.com.

Related: [[the-instrument-answers-about-something-adjacent]], [[boards-for-restyled-apps-follow-the-real-dom]].
