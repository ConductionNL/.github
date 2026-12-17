---
name: fixture-shaped-like-the-code-cannot-catch-shape-drift
description: A hand-written test fixture written in the shape the implementation assumes only proves the code agrees with itself — it cannot detect a mismatch with the real producer
metadata:
  node_type: memory
  type: feedback
  originSessionId: 038e66ae-f811-4fb6-a5e4-37f9de685447
  modified: 2026-08-01T22:38:14.325Z
  hub: hub_tests-doubles-and-fixtures
  visibility: public
---

**2026-08-02, openbuild `apply-v2-channels`.** I wrote `AppChannelApplier` to read
`$template['dataRegisters']`. `AppRepoParser` actually nests them at
`$payload['channels']['dataRegisters']` — and adds the key only for a v2 repo.

Every channel would have resolved to `[]` and reported `declared: 0`. Not an error,
not a crash: **an install that does nothing and returns success** — the precise
failure the change existed to eliminate, reintroduced inside the fix for it.

🔑🔥 **Eight unit tests passed, because I had written the fixtures in the same wrong
shape.** The tests and the implementation agreed with each other while both
disagreed with the real producer. A fixture authored from the same mental model as
the code under test can only ever prove the code is self-consistent.

Found by reading the parser while preparing the live probe — not by any test.

**How to actually defend against it:** drive the REAL producer in at least one test
and feed its output straight into the consumer.

```php
$template = (new AppRepoParser())->parse(files: $v2FileMap, repo: [...]);
$report   = $applier->apply(template: $template);
self::assertSame(1, $report['channels']['connectors']['declared']); // NOT 0
```

Mutation-checked both ways: reverting `channelOf()` to the top-level read turns it
red. Live-confirmed afterwards — `buildiq-spectr` reports `declared 42`, matching
the published artifact's 42 blobs exactly.

**Rule:** whenever two components exchange a structured payload, at least one test
must obtain that payload from the real producer. Hand-rolled fixtures are fine for
branch coverage; they are worthless for shape agreement.

**Corollary that also bit here:** `truncated` crossing an app boundary was a `bool`
flag, and I typed it `int`. Coercing it would have claimed a precise "1 item
dropped" that nobody measured. Types at a boundary are part of the shape.

Related: [[openbuild-v2-channels-parsed-then-discarded]] (the round-trip
half-extension this was fixing), [[api-green-is-not-ui-green]],
[[spec-wording-a-noop-satisfies]].
