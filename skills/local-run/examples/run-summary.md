# Sample local-run summary output

After step 7 the skill prints a table like this. Cost numbers, turns, and PR URL are illustrative — replace with the actual values from each `dev-run.sh` invocation.

```text
=== local-run summary ===

Spec dir : /tmp/todo-mvp-spec
Repo URL : https://github.com/algorithm-conduction/todo-app
PR URL   : https://github.com/algorithm-conduction/todo-app/pull/1

Agent      Turns  Cost (USD)  Verdict
--------   -----  ----------  ------------------
builder      37        0.42   pass (no errors)
reviewer     58        0.71   pass (0 critical, 0 high)
security     49        0.55   pass (0 critical)
--------   -----  ----------  ------------------
total       144        1.68   pass

Logs:
  logs/builder-2026-05-26T10-44-12.jsonl
  logs/reviewer-2026-05-26T10-58-04.jsonl
  logs/security-2026-05-26T10-58-04.jsonl
```

When the builder fails, the run stops before reviewer + security and the output looks like this:

```text
=== local-run summary ===

Spec dir : /tmp/broken-spec
Repo URL : https://github.com/algorithm-conduction/broken-app
PR URL   : (not created — builder failed)

Agent      Turns  Cost (USD)  Verdict
--------   -----  ----------  -------------------------
builder     200        2.10   fail (turn budget hit)
reviewer      —           —   skipped (builder failed)
security      —           —   skipped (builder failed)

Logs:
  logs/builder-2026-05-26T10-44-12.jsonl
```

Result extraction reads the last `type=result` line in each JSONL log and pulls `is_error`, `num_turns`, and `total_cost_usd`. Anything else (intermediate think blocks, tool calls) is ignored for summary purposes.
