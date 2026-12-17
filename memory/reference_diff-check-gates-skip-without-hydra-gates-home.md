---
name: diff-check-gates-skip-without-hydra-gates-home
description: "diff-check.py reports GREEN with the gates row SKIPPED unless HYDRA_GATES_HOME points at the vendored hydra-gates package (a hydra checkout makes it loop forever); and waiting on a build needs tail --pid inside a Monitor, because the block-polling hook refuses until/sleep loops and echo-waiting heartbeats"
metadata:
  node_type: memory
  type: reference
  originSessionId: ed8de7fd-8775-4fc4-a96a-4bed77928131
  modified: 2026-09-15T19:14:16.896Z
  hub: hub_ci-local-verdicts
  visibility: public
---

Found 2026-09-12 while running the diff check on humaniq and dossiq.

**The gates row can be SKIPPED and the run still prints "GREEN for your
change" with exit 0.** `diff-check.py` looks for `scripts/run-hydra-gates.sh`
under `$HYDRA_GATES_HOME`, then under the app's own hydra root, then beside
itself. Run out of the scratchpad with none of those, it skips gates and says
so in one line above a green verdict. A skipped gate looks exactly like a
passed one unless you read the table.

**How to apply:** run it as
`HYDRA_GATES_HOME=<clone>/vendor/conduction/hydra-gates/hydra-gates python3 diff-check.py --no-fetch .`
and read the `gates` row of the table, not the verdict line. The script itself
is on hydra `development`, not on the local checkout's branch:
`git -C hydra show origin/development:scripts/diff-check.py > scratch/`.

🔴 **Corrected 2026-09-14: do NOT point `HYDRA_GATES_HOME` at a hydra checkout
(`<apps-extra>/hydra`).** hydra's `scripts/run-hydra-gates.sh` is a delegator to
the composer package, so the wrapper calls itself: it prints "Delegating"
forever and never runs a gate. All four consolidation lanes hit it on
2026-09-14 and burned 25 to 30 min each before killing it by PID. The vendored
package in the app clone (after `composer install`), or `.github` main's
`hydra-gates/`, finishes in 20 s to 5 min.

⚠️ **phpmd reads a stale `~/.pdepend` cache**: after a fix it kept reporting the
old NPath/length findings on two lanes. Rerun with a fresh `HOME` before
believing a phpmd red on a line you already changed.

**Waiting on a background build:** the `block-polling` hook refuses
`until … sleep` loops AND any command containing "echo waiting". What works:
a `Monitor` whose command IS the build (`npm run build > log; echo EXIT $?`),
one result line, no waiting on anything else.

🔴 **`pgrep -f "<pattern>"` inside a Monitor matches the Monitor's own shell**,
because the pattern is literally in its command line, so `tail --pid` waits
on itself forever and no event ever fires. Two build watchers sat like that
for 20 minutes on 2026-09-12. Run the build in the Monitor instead of
watching for another process.

**`gh` is the snap build and cannot read the scratchpad under `/tmp`:**
`--body-file <scratchpad path>` fails with "no such file". Pass
`--body "$(cat …)"`.

**The local hydra runner (stale checkout) resolves its diff base to the empty
tree** and then measures the WHOLE tree: spec-coverage listed 40 untouched
PHP methods, the widget ratchet read base=0. Read the finding's file names
before believing a NEW; CI is the arbiter for gates.

Related: [[hub_ci-lies]], [[quality-tooling]].

## Zero FAIL lines on a run that checked nothing: staged is not committed (2026-09-13)

Ran `run-hydra-gates.sh --scope-to-diff` with the change STAGED but not committed. The wrapper grepped the log for `] <gate>: FAIL` and counted **0**. The runner's own exit code was **99**, and its log said:

```
ERROR: --base 'origin/development' resolves to HEAD, so the diff is EMPTY
Every gate scopes to COMMITTED history (git diff <base>...HEAD)
The working tree has 3 uncommitted change(s): ...
NOTHING WAS CHECKED.
```

🔑 **The gates diff COMMITTED history. Staging is invisible to them.** Commit first, then run against the base the branch came from.

🔑 **Zero failures and zero checks are the same count.** "No FAIL lines" was true, and would have been reported as green. What told them apart was the runner's exit code and its closing line: a real pass ends `ALL 44 APPLICABLE GATES GREEN — and all 44 of them ran`; a refusal ends `NOTHING WAS CHECKED`. Read the verdict line, never a count of failures, and never an exit code that belongs to the `grep -c` at the end of the wrapper (that one exits 1 on zero matches, which reads like a failure of the opposite kind).

This runner is built to refuse loudly, which is the right design; the risk was entirely in how I read it. Related: [[hub_ci-lies]] (a check that did not run looks exactly like one that passed).

## Through diff-check.py an UNCOMMITTED change reads RED with whole-tree "NEW" findings (2026-09-15)

keepiq, a one-line test fix left uncommitted: `diff-check.sh` printed `gates FAIL 4 new 0 inherited` and "Fix these", naming spec-coverage "322 changed method(s)", gate-53, gate-61 and gate-69. None mentioned a changed file. gate-61's log gave it away: `diff base "4b825dc…" (the empty tree) does not resolve`. Setting `HYDRA_GATE_BASE_REF=origin/development` changed nothing. After `git commit` (still unpushed) the same run read `gates PASS 0 new` in 183 s instead of 680 to 960 s.

🔑 **Commit before the diff check; the gates row only means something when HEAD differs from the base.** The header line tells you: `branch … @ <sha>  base … @ <same sha>` = the gates judged the whole tree. A gates row that takes 10+ minutes on a small change is the same symptom.

**2026-11-23 addendum (lane lp-menu):** two more ways it checks nothing: the gates only see COMMITTED changes (uncommitted edits are not gated), and with HYDRA_GATES_HOME pointing at nothing it prints "NOTHING WAS CHECKED". Point HYDRA_GATES_HOME at a ConductionNL/.github clone (hydra-gates/) and commit before running it.
