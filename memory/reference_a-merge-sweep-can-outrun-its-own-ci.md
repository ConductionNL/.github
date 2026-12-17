---
name: a-merge-sweep-can-outrun-its-own-ci
description: "merging faster than CI completes makes \"green on the current head\" unreachable — the verification target moves every time you merge, and bulk-approving held runs builds a queue that starves it"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-27T05:52:18.759Z
  hub: hub_ci-run-state
  visibility: public
---

🔴**A FLEET MERGE SWEEP CAN OUTRUN ITS OWN CI, AND THEN NOTHING IS VERIFIABLE.**

2026-08-27. Verifying "every app is E2E-green on `development`" needs two facts:
the run passed, **and** it ran on the current head. The second one moves every
time you merge.

Measured mid-sweep: 8 of 17 apps had a green E2E describing a tree **1–6 commits
behind** their head. Twenty minutes later the numbers were **identical** —
`openregister:+1 opencatalogi:+1 pipelinq:+5 learniq:+3 portaliq:+5 decidiq:+1
keepiq:+1 hermiq:+6`. Not a stall: CI was completing runs the whole time
(05:40, 05:45, 05:50). Development was simply moving as fast as E2E finished.

🔑**A static "commits behind" number across two samples is a TREADMILL, not a
stall — check whether runs are completing before concluding CI is stuck.** I
briefly read it as a stall, twice.

## What creates the queue

Approving the held-run backlog in bulk is the accelerant. One pass approved
**142 runs**; the eight repos then carried **167 queued, 0 in progress**, at
~20 minutes per E2E. That is hours of queue created in one command, and every
merge on top of it extends the lag.

🔑**Approve in batches sized to what CI can absorb, or accept that verification
pauses until it drains.**

## The way out

Stop merging into the repos you intend to verify, let the queue drain, THEN
measure. Trying to do both at once produces a green that is always about a tree
that no longer exists — the same defect as
[[a-pr-green-describes-only-its-first-commit]], self-inflicted at
fleet scale.

⚠️Also: 0 `in_progress` with a large `queued` looks alarming and usually is not.
Compare the newest COMPLETED run's timestamp against the clock before calling it
an outage — I raised a false alarm on that once, then nearly did it again.
