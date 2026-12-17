---
name: a-test-class-below-unittest-main-never-runs
description: "Appending a test class BELOW `if __name__ == '__main__': unittest.main()` silently drops it — the suite reports OK on a smaller count, and `python -m unittest` hides the bug because it never sets __main__"
metadata:
  node_type: memory
  type: reference
  originSessionId: 099448d4-55c4-42f3-b582-dc891c804bec
  modified: 2026-08-20T05:22:47.491Z
  hub: hub_ci-probe-design
  visibility: public
---

Appending a test class **after** the trailing `if __name__ == "__main__":
unittest.main()` block means the class is **never even defined**, let alone
collected: `unittest.main()` runs at the line it occupies and exits the
process there.

**Measured (2026-08-20, hydra-gates gate-7 fix):** two new regression tests
appended to `scripts/lib/test_check_no_admin_idor.py` took the CI count from
**169 to 169**. The run printed `OK`. A green `OK` on a suite two tests
smaller is indistinguishable from a green `OK` on the full one.

🔑 **The invocation hid it.** I ran `python3 -m unittest test_checker` — under
`-m unittest` the file is *imported*, so `__name__ != "__main__"`, the main
block never fires, every class gets defined, and all **171** were collected.
CI runs `python3 scripts/lib/test_*` (see `hydra-gates/tests/
run-helper-suites.sh`, which DISCOVERS suites rather than listing them), where
`__name__ == "__main__"` and the count silently drops.

**So:** run a test file the way the RUNNER runs it, not the way that is
convenient — this is [[a-gate-that-supplies-the-condition-it-tests]]'s sibling:
*a probe must reach its subject the way shipping code does*, and here the
"shipping" invocation is CI's. Keep the main block **last** in the file, with
a comment saying why.

**And check the COUNT, not the verdict.** `OK` is not the evidence; `Ran N
tests` is. Same shape as [[a-fixture-that-never-starts-skips-two-thirds-of-a-suite]]
("22 passed" was two thirds of the suite not running) and
[[my-own-ci-waiter-read-3-of-34-checks-as-green]] — assert a job/test-count
floor.

An expression of [[patterns]]' one lesson: **a check that did not run looks
exactly like one that passed.**
