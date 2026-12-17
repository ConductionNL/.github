---
name: set-e-is-suspended-in-a-function-tested-by-or
description: "In `f || RC=$?` bash disables set -e inside f AND returns f's last command's status, so a guard on the last command of a case arm proves nothing"
metadata:
  node_type: memory
  type: reference
  originSessionId: 72a16f3d-8307-4769-a16e-8a7b50704bf4
  modified: 2026-08-27T18:33:35.124Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

Refactoring a CI matrix into a loop (`for T in $TOOLS; do run_tool "$T" || RC=$?; done`)
changes error semantics in two ways that interact:

1. **`set -e` is SUSPENDED inside a function invoked on the left of `||`.** A failing
   command no longer aborts; execution falls through to the next statement.
2. **A bash function returns its LAST executed command's status.**

Together these mean a failing command that happens to be **last** in its `case` arm
still returns non-zero — correctly, by accident. A failing command that is **not**
last lets the *next* command's success become the function's verdict. That is a red
tool reported green, inside the job that exists to catch red tools.

So the guards (`cmd || return $?`) are **only load-bearing on non-last commands** —
`composer install` before `composer audit`, `npm ci` before `npm audit`,
`require_script` before the tool itself.

🔑 **THE TEST-DESIGN LESSON, which is the real point.** My first test suite for this
passed with **every** `|| return $?` guard removed. It only exercised tools that were
last in their arm, where bash returns the right status anyway — so it measured
nothing and would have shipped the bug. The `--positive-control` mode (strip the
guards, require the suite to go red) is what exposed it. See
[[would-the-instrument-say-the-same-thing-if-it-were-broken]] and [[would-the-instrument-say-the-same-thing-if-it-were-broken]].

Also: `cd` inside such a function persists into the next loop iteration. Wrap the
call in a subshell — `( run_tool "$T" ) || RC=$?` — so a tool that `cd`s (npm audit
does) cannot move the working directory for the tool after it.

Live in `ConductionNL/.github` `quality.yml` (`consolidate-tool-legs`) and asserted by
`scripts/test-consolidated-tool-legs.py`, which extracts the shell FROM the workflow
rather than copying it — a copy drifts and then tests a fiction.
