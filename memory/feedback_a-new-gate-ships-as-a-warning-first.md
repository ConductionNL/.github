---
name: a-new-gate-ships-as-a-warning-first
description: "I merged gates 112 and 113 blocking; they would fail 14 of 21 repos on inherited debt, and the codebase already told me not to."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 28343746-5eb0-4045-a5f0-d08575b13661
  modified: 2026-09-08T12:03:32.402Z
  hub: hub_release-and-branch-protection
  visibility: public
---

I shipped two new hydra-gates as **blocking** on 2026-09-08. Within the hour
they would fail **14 of the 21 fleet repos** on debt no PR had introduced.

    gate-113  integriq filinq launchpad larpinq dossiq(15) pipelinq
              decidiq buildiq keepiq hermiq(6)
    gate-112  openregister(53) opencatalogi integriq stackiq dossiq
              pipelinq learniq portaliq decidiq hermiq

🔑 **Every one of the 21 sets `enable-hydra-gates: true`, and CI resolves
hydra-gates at `@main`** ([[ci-resolves-hydra-gates-at-main-not-the-vendored-tag]]).
So merging a gate here is a fleet-wide behaviour change the same minute, with
no per-repo pin to stage it behind. I never checked the enablement before
merging — only the finding counts.

⚠️ **THE CODEBASE ALREADY SAID NOT TO.** `e2e-skip-blocking` defaults false with
the reason written out: *"eight apps carry findings today and a gate that turns
them all red at once is a gate nobody can turn on"*. I quoted that same argument
inside gate-113's own docstring, about its 4,898 unverifiable claims — and then
blocked on the smaller set anyway.

**So: a new full-tree gate ships as `_warn`, with a per-repo env opt-in to
block.** `_warn` is already in `run-hydra-gates.sh` for exactly this: the count
is real and printed, it still registers in `_EMITTED_GATES` so the COVERAGE
line cannot quietly shrink, and it does not reach `_FAILED`.

**Before merging any gate, measure two things, not one:**

    1. the findings per app        (I did this)
    2. which apps ENABLE the gates (I did not)

Only decidiq's development had actually re-run and gone red; the other 13 would
have gone red on their next push. Caught because I chased an unrelated red and
found gate-113 was the only failing gate in decidiq's run.

Related: [[a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix]] is the
same lesson, which I had already written down.
