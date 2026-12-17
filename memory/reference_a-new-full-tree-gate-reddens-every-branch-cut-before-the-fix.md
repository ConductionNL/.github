---
name: a-new-full-tree-gate-reddens-every-branch-cut-before-the-fix
description: "gate-96 shipped mid-day and is FULL-TREE, so every branch cut before development's cleanup went red on content its author never touched — the fix is update-branch, not a code change"
metadata:
  node_type: memory
  type: reference
  originSessionId: 15085bb3-b9a6-4fe0-a234-93bbc508be78
  modified: 2026-08-26T21:00:18.921Z
  hub: hub_release-and-branch-protection
  visibility: public
---

🔴🔥**A NEWLY SHIPPED FULL-TREE GATE REDDENS EVERY OPEN BRANCH AT ONCE, ON
CONTENT NOBODY IN THOSE BRANCHES TOUCHED.**

2026-08-26: `[gate-96] manifest-copy-style` (voice.md §8 — em-dashes and
double-dashes are AI tells) appeared in the shared `conduction/hydra-gates`
package **mid-day**. It is explicitly **FULL-TREE, not diff-scoped** — the source
says so: *"The em-dashes are already in the tree."*

Development got cleaned quickly. Every branch **cut before that cleanup** then
failed the gate on manifest copy its author never edited:

| repo | gate-96 findings on the PR | on development |
|---|---|---|
| pipelinq | 13 | **0** |
| shillinq | 24 | **0** |
| learniq | 1 | **0** |

🔑**THE TELL IS THE GATE COUNT, NOT THE GATE NAME.** The development run at 10:00
printed **78** `[gate-N]` lines; the PR run printed **80**. Comparing counts
proved the gate was NEW rather than newly-failing — `grep -c "gate-96"` on the
older log returned **0**.

**The fix is `gh api -X PUT repos/{o}/{r}/pulls/{n}/update-branch`, not a code
change.** I nearly went hunting for 13 strings to rewrite in a file my diff never
opened.

## Running a fleet gate locally

hydra-gates is fetched at CI time, **not vendored**, so it is not under
`vendor/conduction/hydra-gates` in a fresh clone. Fetch the script itself:

    gh api "search/code?q=<gate-name>+repo:ConductionNL/.github" --jq '.items[].path'
    gh api repos/ConductionNL/.github/contents/<path> --jq .content | base64 -d > /tmp/gate.py
    python3 /tmp/gate.py .

That turned an hour of guessing into one run. My hand-rolled approximation of
the rule found 1 finding where the real gate found 13 — **a reimplementation of a
gate is not the gate.**

⚠️Also note `run-hydra-gates.sh` prints `RESULT: N GATE(S) FAILED` and **exits
with the failure COUNT**, not a boolean. See
[[my-own-gate-tripped-the-suite-that-catches-gates]].
