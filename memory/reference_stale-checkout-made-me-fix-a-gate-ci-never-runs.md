---
name: stale-checkout-made-me-fix-a-gate-ci-never-runs
description: "The .github submodule checkout was 29 commits behind main, so I reproduced a gate finding against an implementation CI does not run, rewrote it, and overwrote a test suite I could not see"
metadata:
  node_type: memory
  type: reference
  originSessionId: f99d909d-3dee-49ba-9cfc-922b431df8d3
  modified: 2026-08-07T09:46:08.350Z
  hub: hub_ci-stale-world
  visibility: public
---

2026-08-07, openconnector gate-9. The local `.github` submodule sat on a
feature branch **29 commits behind `origin/main`**, and `hydra-gates-ref`
defaults to `main` — so the gate package CI runs and the one on my disk were
different programs.

I read the local `check_semantic_auth.py`, "reproduced" the finding, decided
the rule was over-broad, rewrote it, wrote a 12-test suite, and only then
noticed `git rev-list --left-right --count origin/main...HEAD` said `29 1`.
Everything I had built was against a version nobody runs. `origin/main`'s
version already had the `_SELF_AUTH_RE` self-auth exemption I had just
invented — my pre-compaction memory of it was **right** and I overrode it
with what the stale file said.

Worse: `origin/main` already shipped `test_check_semantic_auth.py`, 252 lines
including a `RemediationTextIsSafe` class asserting the finding STRING never
tells a developer to remove `#[PublicPage]`. My `Write` overwrote it —
**Write did not refuse, because the file did not exist in the stale tree.**
"Write refuses to clobber a file you haven't read" is only a guard against
files that exist in the tree you are looking at.

🔑🔥 **Before editing any shared/pinned tooling, print the divergence:**
`git rev-list --left-right --count origin/<ref>...HEAD` and
`git diff --stat origin/<ref> HEAD -- <the file>`. A file that differs by
"6 insertions, 73 deletions" going main→HEAD means **main is the bigger one**
and you are the stale side.

🔑 The decisive instrument, once suspected: run BOTH versions against the real
subject and diff.
`git show origin/main:<path> > /tmp/gate_main.py` then run stale vs main vs
patched over the same files. That is what showed the callback finding was
already fixed by my controller change and that `UserController::login` was the
only true remainder.

🔑 Fleet-impact measurement is cheap and belongs in the PR body: running old
vs new over **761 fleet controllers** turned "I think this is over-broad" into
"2 false positives removed, 25 previously invisible true positives revealed".

Related: [[dead-gates]], [[spec-wording-a-noop-satisfies]],
[[canonical-repo-not-local-checkout]].
