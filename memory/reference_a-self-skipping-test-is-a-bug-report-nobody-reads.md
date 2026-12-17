---
name: a-self-skipping-test-is-a-bug-report-nobody-reads
description: "pipelinq carried 22 tests that markTestSkipped with a BUG message instead of failing; stripping every skip and running is the one measurement that separates live bugs from stale claims, and 4 of the 22 were misdiagnoses whose \"fix\" would have shipped a bug."
metadata:
  node_type: memory
  type: reference
  originSessionId: 7f52edaa-f610-4493-8e8f-48057a1330dd
  modified: 2026-09-03T19:36:34.983Z
  hub: hub_tests-runs-that-never-ran
  visibility: public
---

Found on pipelinq 2026-09-03: **22 unit tests called `markTestSkipped()` with a
message beginning `BUG:`**, each documenting a real shipped defect and then
declining to fail. A green suite, 40 skips, and eight security defects live in
production.

🔑 **The measurement that settles it, and the only one that does:**

```bash
# strip every BUG skip, run, and read the FAILURES
grep -rl markTestSkipped tests/Unit | xargs <script removing the calls>
./vendor/bin/phpunit tests/Unit          # failures = live bugs
```

Reading the code one file at a time is far slower and gets it wrong: the
message describes the bug as it was WHEN WRITTEN, and the code moves.

⚠️ **A failure is not proof either.** Four of the 22 failed because the FIXTURE
defeated the guard, not because the bug existed: `createConfiguredMock(Policy,
['isPrivileged' => true])` made every caller privileged, so the 403 path was
unreachable and the test "proved" an IDOR that was already guarded at all 11
sites. The controller even said so — *"this is a group check and not an
ownership one"*. Acting on those reports would have added a customer-ownership
check to STAFF endpoints and broken the CRM. See
[[a-gate-finding-is-a-question-not-an-instruction]] — a skipped test's BUG
claim is exactly the same kind of question.

🔑 **Per fix, revert it and watch the test go red.** A test that still passes
with the bug reinstated is decoration. This caught two fixtures that were
silently asserting an outage: a bare mock answers `''`/`false`, which after a
fix that READS the return value now means "the write failed", so every
happy-path test using that default was asserting failure.

🔑 **One fix is not the class.** The SLA `register`/`schema`-outside-`filters`
bug was reported at two sites; grepping `lib/` for the shape found a **third**,
in a file no test covered.

Recurring shapes worth grepping for anywhere in the fleet:
- an endpoint returning 200 over a write whose failure it never read
- `max(0.0, $x)` clamping an INPUT that should have been rejected
- a denylist of credential names (it will always miss the next one)
- a whole-second timestamp used to ORDER events →
  [[a-whole-second-timestamp-cannot-order-events-in-the-same-second]]
