---
name: claude-md-mandates-a-diff-check-script-that-does-not-exist
description: "CLAUDE.md's verification order names `hydra/scripts/diff-check.sh` as the only thing to run while building, and that file does not exist anywhere under apps-extra; the working equivalent is the vendored hydra-gates runner with --scope-to-diff"
metadata:
  node_type: memory
  type: reference
  originSessionId: f737b107-b14a-4455-8b30-9acb0adae439
  modified: 2026-09-19T15:27:51.339Z
  hub: hub_patterns-ci-gates-and-tooling
  visibility: public
---

**2026-09-19.** CLAUDE.md's "Verification Order" says, in bold, that while
building you run `hydra/scripts/diff-check.sh` and *"nothing else runs while you
build"*.

**That file does not exist.** Verified twice, from two directions:

    ls apps-extra/hydra/scripts/diff-check.sh   -> No such file or directory
    find apps-extra -maxdepth 4 -name 'diff-check*' -not -path '*/node_modules/*'
                                                -> (nothing)

An implementing agent briefed on that instruction found the same and substituted
the equivalent unprompted. Memory
[[diff-check-gates-skip-without-hydra-gates-home]] describes `diff-check.py`'s
behaviour, so the script existed at some point; it is gone now.

## What to run instead

    vendor/conduction/hydra-gates/hydra-gates/scripts/run-hydra-gates.sh \
        --scope-to-diff --base origin/development

plus eslint / phpcs / vitest / phpunit narrowed to the changed files. That
reproduces what the instruction is asking for: gates classified NEW (a line you
touched) versus INHERITED (a line you did not), with only NEW counting.

The `HYDRA_GATES_HOME` trap in [[diff-check-gates-skip-without-hydra-gates-home]]
is moot on this path, because the vendored runner is invoked directly rather than
discovered.

## Why it is worth fixing rather than routing around

A missing script fails loudly, so nobody silently skips the gate — but every
session spends turns rediscovering it, and an agent that "substitutes something
equivalent" is choosing its own gate coverage. Worth correcting in
`apps-extra/.claude/CLAUDE.md`, alongside the other gap found the same day:
[[check-strict-and-npm-lint-do-not-cover-every-required-ci-check]].
