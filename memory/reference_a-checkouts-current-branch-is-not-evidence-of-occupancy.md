---
name: a-checkouts-current-branch-is-not-evidence-of-occupancy
description: I broadcast "procest is live on #2013's branch" to four sessions; it had moved 50 seconds after I read it, and the reflog I never opened held the real answer.
metadata:
  type: feedback
  node_type: memory
  hub: hub_git-safety
  visibility: public
---

Reading another session's checkout with `git branch --show-current` and reporting
the answer as occupancy. I read `apps-extra/procest` at 21:31:02 on
`dq2-the-case-page-finished`, told four sessions a session was live in it on
#2013's branch, and it checked out `development` at 21:31:52. A peer caught it
from its own reading before I did.

**Why:** the current branch is a sample of a moving value, and its staleness is
invisible in the reading. The reflog is the instrument that answers the actual
question, it was available before I sent anything, and it says something the
snapshot cannot:

```
21:33:35  pull -q --ff-only origin development: Fast-forward
21:31:52  checkout: moving from dq2-the-case-page-finished to development
21:16:22  checkout: moving from development to dq2-the-case-page-finished
19:38:06  checkout: moving from dq1-case-folder to development
19:22:44  checkout: moving from development to dq1-case-folder
```

Checkout onto a topic branch, work, checkout back, pull. Twice, the same shape.
That is one session using the clone carefully, which is the OPPOSITE of the
conclusion I broadcast. A snapshot cannot distinguish a disciplined
checkout-work-return cycle from a stranger trampling a branch; the pattern can.

**How to apply:** never report another checkout's branch as a fact about what a
session is doing. Read `git reflog --date=iso` first and report the PATTERN
("in continuous use, five switches today, treat it as occupied") rather than the
instantaneous value ("it is on branch X"). A pattern stays true for the length of
the message; a branch name does not.

🔑 **The safety advice survived being wrong, and that hid the error.** "Use your
own clone" was right whatever procest read, so nobody had cause to check my
premise — the peer who corrected me did so from an unrelated reading. Correct
reasoning to a true conclusion is the case where a false premise goes unnoticed
longest. When the advice would be identical either way, the supporting fact is
doing no work and should be left out.

🔑 **Correct it to everyone who got it, not just to whoever caught it.** Four
sessions had the stale claim; one found the error. The other three would have
kept it.

→ [[two-agents-in-one-checkout-corrupt-each-others-runs]]
→ [[check-for-a-parallel-fix-before-building-one]]
→ [[absence-in-the-place-i-looked-is-not-absence]]
