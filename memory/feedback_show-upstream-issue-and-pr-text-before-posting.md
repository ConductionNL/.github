---
name: show-upstream-issue-and-pr-text-before-posting
description: "Never post an issue, PR body or comment to an upstream repo before Ruben has seen and approved the exact text"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2de96f13-c99e-4aeb-a254-c4defcf4624e
  modified: 2026-09-22T16:14:06.514Z
  hub: working-style
  visibility: public
---

Show Ruben the **exact text** of any upstream issue, PR description or review comment and wait for approval before posting it. "Go ahead and file it" authorises the action, not the words.

**Why:** on 2026-09-22 I filed nextcloud/assistant#657 and opened PR #658 under Ruben's GitHub account. He approved the issue draft, but never saw the PR body or the linking comment before they went public. Nextcloud's own [[nextcloud-ai-contribution-policy]] forbids exactly this: an agent may not write issue reports or PR descriptions on the contributor's behalf, and may not open them autonomously. The text carried his name and he could not have defended words he had not read.

**How to apply:**
- Paste the full body in chat, wait for an explicit go, then post. One extra round trip.
- Approval of an issue draft does NOT extend to the PR body, the linking comment, or any later reply in the thread. Each gets its own review.
- This applies to every upstream project, not only Nextcloud. Our own ConductionNL repos are the exception, where the `create-pr` skill's conventions govern.
- Anything posted under someone else's identity raises the bar, not lowers it.
