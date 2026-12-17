---
name: payouts-test-testwithdrawandraiseagain-is-a-microtime-flake-not-a-regression
description: "dossiq PayoutServiceTest::testWithdrawAndRaiseAgain fails intermittently in check:strict because PayoutService::buildReference hashes (string) microtime(true), which keeps 4 decimals, so two calls inside 100 microseconds collide."
metadata:
  type: reference
  node_type: memory
  hub: hub_ci-local-verdicts
  harvested_from: e7f5038b-4a0d-433d-b9dd-e4a887517d1d.md
  harvest_run: 2026-11-23-0900
  visibility: public
---

17-18 Oct 2026, seen by INT-DQ, BLD-Dq-E and BLD-Dq-C on branches that never touch Money/Payout code. The test passes 5/5 alone. Real fix belongs in the debt sweep: use hrtime or random_bytes in buildReference. Same family: `caseTasksTab` and `selectAllScope` vitest specs pass alone and fail once under full-suite load (timing flakes).
**How to apply:** rerun the failing test alone before calling a batch red; do not drop a branch for it, and do not fix it inside a screens batch.
