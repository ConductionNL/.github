---
name: a-mock-callback-gets-positional-args-even-for-named-calls
description: "PHPUnit willReturnCallback() receives the call's arguments positionally even when the code calls with named arguments, so $args['schema'] is undefined and a golden test silently records nulls"
metadata:
  node_type: memory
  type: reference
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

PHPUnit's `->willReturnCallback(function (...$args) { ... })` gets the arguments **by position**, even when the production code calls the mocked method with named arguments (`hasPermission(schema: $s, action: 'read')`). `$args['schema']` is undefined; `$args[0]` is the schema.

Why it matters: in a recording (golden) test the undefined key is only a PHP warning, so the fixture is generated with `null` in place of the real argument and the test stays green against that wrong recording. Seen 2026-10-29 in L5b's openregister golden tests (MergeHandler `update()` register/schema recorded as null, `addFile` keys undefined) before it was caught by reading the generated fixture.

Rule: in a mock callback index by position (`$args[0]`, `($args[4] ?? true)` for defaulted trailing params), check the real signature for the order, and read a few generated fixture entries before committing a golden. Related: [[hub_tests-doubles-and-fixtures]].
