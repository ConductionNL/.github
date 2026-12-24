---
name: two-agents-in-one-checkout-corrupt-each-others-runs
description: Dispatching a new agent into a working copy while the previous agent is still verifying there silently corrupts the first agent's checks, because a branch switch under a running gate makes the diff read as empty
metadata:
  type: reference
  node_type: memory
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

2026-09-08 I reused the `dossiq-specs-2` clone for a new change as soon as its previous agent said "PR open", while that agent was still re-running its gates. The new agent checked the shared copy out to its own branch mid-run, and gate-47 then reported that the diff touched no `src/` at all: a clean pass over the wrong tree. The first agent noticed, discarded the verdict and re-ran in a detached worktree nobody else could move.

**Why it is dangerous rather than merely annoying:** the corrupted run does not error. A delta gate whose base and head resolve to the same tree reports "not applicable" or zero findings, which reads exactly like green.

**How to apply.** A working copy belongs to ONE agent until it has delivered its final message, not until it has opened its PR: verification, conflict resolution and re-runs all come after that. Either wait, or give the new agent its own clone. An agent that must protect itself can pin a detached worktree at the sha it is verifying. Related: [[the-shared-dev-instance-is-cycled-by-other-sessions]], [[the-five-delta-gates-report-not-applicable-without-a-base]].

## 🔴🔥 THE SCRATCHPAD IS SHARED TOO, AND IT SILENTLY REWRITES EVIDENCE

2026-09-09. An agent's `e2e.log` in the session scratchpad was **overwritten by a
different agent's run**, and a second file it had written was gone entirely. It
noticed only because its script and its hand analysis disagreed about the same
filename. It was one step from reading another agent's run as its own baseline.

The scratchpad reads like private working space. It is not: every agent in the
session shares one directory, and generic names collide by construction.

    $SCRATCHPAD/e2e.log        ← three agents will pick this name
    $SCRATCHPAD/build.log      ← so will four

🔑 **Write evidence to a private directory**, under your own clone or a
uniquely-named path. Reserve the scratchpad for things you will read back within
the same tool call.

⚠️ **The failure is silent and it corrupts a CONCLUSION, not a run.** A corrupted
checkout usually breaks loudly. A rewritten log produces a confident number about
somebody else's work, and every downstream comparison inherits it. This session
had already spent hours arguing from baselines that turned out to be stale; a
swapped log is the same error with no tell at all.

🔑 The tell that caught it: **two instruments disagreeing about the same input.**
A script and a hand count over one filename should never differ. When they do,
suspect the input before either instrument.

## 2026-09-19: the WORKSPACE checkouts are shared, and `git checkout -b` is the collision

The rule above was written for lanes given their own clones. It does not cover the
obvious case: `apps-extra/<app>` is ONE checkout per app, and any other session
working that app is in the SAME working tree.

I ran `git checkout -b feat/nc-dashboard-widget-flag origin/development` in
`apps-extra/nextcloud-vue` while another session was mid-task on
`fix/widget-column-labels` there. The HEAD reflog afterwards reads, in order:

    checkout: moving from development to fix/widget-column-labels   <- them
    checkout: moving from fix/widget-column-labels to feat/...      <- ME, mid-task
    commit: fix(object-list): label a column from the schema...     <- them, ONTO MY BRANCH
    reset: moving to HEAD~1                                         <- them, undoing it

Their commit landed on my branch because I had moved the tree under them. Nothing
was lost this time (their branch pointer ended up on the commit, and I had not
committed), but the near-miss was total: had I run `git commit` with my own paths,
their two staged files were sitting in the index the whole time — the index trap
and this one compose.

🔑 **Before `git checkout -b` in a shared `apps-extra/<app>` checkout, look first**,
in one command: `git status --porcelain` (uncommitted work that is not yours) and
`git reflog -5 --date=relative` (a checkout or commit minutes old means someone is
live). A dirty tree you did not dirty is a STOP, not a thing to work around.

🔑 **If you are already in it**: do not try to restore their state, you will race
them. Save your own work OUT of the tree (`git diff -- <your paths> > <scratchpad>/x.patch`
plus full copies), `git checkout -- <your paths>` so your edits cannot be swept
into their next `git add -A`, and hand it to the user. Touch nothing else.

🔑 The detection that works for "is anyone live in this directory" is
`readlink /proc/*/cwd`, never `pgrep -f` (it self-matches) — see
[[clean-and-pushed-does-not-mean-idle]]. But the reflog is the cheaper first check,
because it shows intent with timestamps.

## A message to a FINISHED agent resumes it (2026-09-23)

I sent a "FYI, merge this" note to a lane that had already delivered its final report, then did the merge myself in its clone, assuming it was idle. The note RESUMED the agent, and it ran the same merge in the same clone at the same moment. Harmless that time (my merge was a no-op), but it was two actors in one checkout. 🔑 After SendMessage to a lane, its clone is its own again until its NEXT final message: either message it OR act in its clone, never both.

**Sequel, 16 Oct 2026: the coordinator is the second agent too.** Lanes kept handing back before my "merged" message reached them, so I did the mount's ff + `npm ci` + build myself, but the same message had already resumed the lane, which ran its own `npm ci` + build in the same mount at the same moment. My build died on `MODULE_NOT_FOUND` (webpack-cli gone mid-install). 🔑 once you have messaged a lane about a mount, the mount is the lane's again: never act in it yourself; ask the lane, or wait for its final report.

- 18 Sep 2026: a scoped `git commit -- <paths>` in a shared clone swallowed the other agent's uncommitted work (a MountCapabilityProbe binding in filinq).
- 19 Sep 2026: a claims register prevents collisions only when its entries use the same units. One claim named a change, the other named four files, and dossiq#2994 duplicated #2990. Claim the change AND the surfaces it touches.
