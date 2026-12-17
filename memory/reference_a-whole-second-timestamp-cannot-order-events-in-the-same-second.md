---
name: a-whole-second-timestamp-cannot-order-events-in-the-same-second
description: "A test that flakes ~1 run in 5 and carries a sleep(1) with a comment explaining why is not a flaky test — it is a product ordering bug, and the sleep is the tell."
metadata:
  node_type: memory
  type: reference
  originSessionId: 7f52edaa-f610-4493-8e8f-48057a1330dd
  modified: 2026-09-03T19:36:50.333Z
  hub: hub_tests-assertions-and-mutation-checks
  visibility: public
---

pipelinq's `ConsentServiceTest` failed roughly **one full-suite run in five**.
It looked like the e2e flakiness tracked in #1423. It was not.

`ConsentService::nowIso()` returned `gmdate('Y-m-d\TH:i:s\Z')` — **whole
seconds** — and `loadLatestRecord()` orders consent events by that string. Two
changes inside one second therefore had **no defined order**, so "the latest
consent", which is the entire question that service answers and a legally
meaningful one, came down to which row the store happened to return first. Opt
out and back in within a second and the opt-out could win.

🔴 **THE TELL WAS IN THE TEST, WRITTEN DOWN, AND IGNORED:**

```php
// Force the next record to land later — usort uses
// recordedAt and gmdate seconds. Add a delay.
sleep(1);
```

A `sleep()` whose comment explains a production ordering rule is not a timing
workaround, it is an unfiled bug report. **Grep the suite for `sleep(` and read
every comment beside one.**

🔑 **Proving it is a product bug, not a test bug:** delete the sleep. If the
test then fails EVERY run, the ordering is broken for real; if it still flakes,
it is scheduling. Here it failed 4/4 with the sleep gone and the old timestamp,
and passed 8/8 once fixed.

Two traps in the fix:

1. **`strtotime()` is not enough** — it truncates to whole seconds and
   re-creates the tie. Compare instants: `new DateTimeImmutable($s)` then
   `format('U.u')`.
2. **A string compare cannot span the transition.** Old records read
   `…T12:00:00Z`, new ones `…T12:00:00.123456Z`, and `'Z' > '.'`, so a strcmp
   would rank the OLDER record later for the whole migration window.

Related: [[a-self-skipping-test-is-a-bug-report-nobody-reads]],
[[the-same-sha-run-twice-settles-flaky-versus-broken]].
