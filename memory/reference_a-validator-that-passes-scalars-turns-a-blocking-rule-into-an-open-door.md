---
name: a-validator-that-passes-scalars-turns-a-blocking-rule-into-an-open-door
description: "FlowExpression::isValid() returns TRUE for any non-array, so a rule written as a string passes save-time validation and then evaluates truthy, authorizing everything it was written to block"
metadata:
  node_type: memory
  type: reference
  originSessionId: 47058d1b-133f-40ac-83b6-75a8f1297ca7
  modified: 2026-09-10T14:00:18.277Z
  hub: hub_gates-defects-behind-green
  visibility: public
---

Found 2026-09-10 while specifying `openregister/openspec/changes/lifecycle-declarative-conditions`
(a declarative JSONLogic `condition` on `x-openregister-lifecycle` transitions).

`FlowExpression::isValid()` (openregister `lib/Service/Flow/FlowExpression.php`, ~line 166)
opens with `if (is_array($logic) === false) { return true; }`, commented
"Scalars are literals and always valid; only a rule object can be malformed."
That is correct for a flow expression. It is a **fail-open** hole the moment
the expression is used to GATE something.

**The trap has two halves, and it needs both to bite.** The same annotation
already has a `condition` key one level deeper, at
`transitions.<action>.actions[].condition`, in a DIFFERENT dialect: a string
`@self.<field> == '<value>'` parsed by regex in `LifecycleActionExecutor::evaluateCondition()`.
So an author copying that string up one level writes something that looks
right, passes `isValid()` because it is a scalar, and then evaluates as a
truthy literal at runtime. The transition it was written to block is
authorized for everyone.

🔑 **I flagged the risk in the WRONG DIRECTION first.** I warned that
`isTrue()` returns false for anything it cannot evaluate, so a typo means
"always block". That is the safe failure. The dangerous one is the scalar that
never reaches `isTrue()`'s error path at all. When reasoning about a
guard expression, ask which way the failure points before assuming it
fails closed.

**Generalisation.** A validator written for a permissive context (store what
the author typed) is not automatically fit for a restrictive one (decide who
may proceed). Reusing it across that boundary is the bug. Before reusing a
`isValid`-shaped helper as a gate, feed it the degenerate inputs: a bare
string, a number, `true`, `[]`, `{}`.

Related: [[a-guard-test-must-be-mutation-checked]] — the happy-path test
passes with this bug present, so only a deliberately-broken-expression test
finds it. Same family as [[every-defect-i-hit-today-reported-success]].

Second finding from the same session, unrelated mechanism, same silence:
`LifecycleValidationListener` returns early when a schema declares no
`transitions` (a deliberate escape hatch for apps that own their own state
engine, e.g. procest). A **graph-mode** lifecycle declares `graph` and no
`transitions`, so it falls through that hatch and is **ungated on the ordinary
save path entirely** — any value can be written into a graph-mode lifecycle
field via `saveObject()`. Shipped behaviour, owned by the planned
`lifecycle-graph-enforcement` change. A deliberate escape hatch plus a later
feature that happens to match its shape is how an unenforced path appears with
nobody having decided on it.
